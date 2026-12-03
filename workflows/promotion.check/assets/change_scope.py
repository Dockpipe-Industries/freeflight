# SPDX-License-Identifier: Apache-2.0
"""Reuse full base qualification for verified no-content or CodeQL-pin PRs."""
import datetime
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
import urllib.parse
import urllib.request


CODEQL = ".github/workflows/codeql.yml"
CODEQL_PIN = re.compile(
    r"( +\- uses: github/codeql-action/(?:init|analyze)@)[a-f0-9]{40}"
    r"(?: +# v\d+\.\d+\.\d+)?"
)
QUALIFICATION_JOBS = {
    "Promotion policy",
    "Disposable static bootstrap",
    *(f"Qualify ({runner})" for runner in (
        "ubuntu-24.04", "windows-2022", "macos-15", "ubuntu-24.04-arm", "ubuntu-22.04"
    )),
    "Qt WebAssembly site (staging)",
    "Qt WebAssembly site (production)",
}


def git(*args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", *args], text=True,
        encoding="utf-8", stderr=subprocess.DEVNULL, timeout=20,
    )


def commit(value):
    if not re.fullmatch(r"[a-f0-9]{40}", value) or value == "0" * 40:
        raise ValueError("invalid event commit")
    return value


def codeql_pins_only(base, candidate):
    paths = git("diff", "--no-renames", "--name-only", "-z", base, candidate, "--")
    if paths != CODEQL + "\0":
        return False

    before, after = [git("ls-tree", ref, "--", CODEQL) for ref in (base, candidate)]
    if not all(entry.startswith("100644 blob ") for entry in (before, after)):
        return False

    def normalize(ref):
        lines = git("show", f"{ref}:{CODEQL}").split("\n")
        return [match.group(1) if (match := CODEQL_PIN.fullmatch(line)) else line
                for line in lines]

    return normalize(base) == normalize(candidate)


def comparison(event, candidate, ref):
    pull = event["pull_request"]
    branch = pull["base"]["ref"]
    if branch not in {"dev", "js/dev", "staging", "master"}:
        return None
    base = commit(pull["base"]["sha"])
    head = commit(pull["head"]["sha"])
    candidate = commit(candidate)
    if (ref != f"refs/pull/{event['number']}/merge" or
            git("rev-parse", "HEAD").strip() != candidate or
            git("status", "--porcelain") or
            git("show", "-s", "--format=%P", candidate).split() != [base, head]):
        raise ValueError("checkout does not match the pull request merge candidate")

    base_tree = commit(git("rev-parse", "--verify", f"{base}^{{tree}}").strip())
    candidate_tree = commit(git("rev-parse", "--verify", f"{candidate}^{{tree}}").strip())
    if base_tree == candidate_tree:
        source = base
        if branch in {"staging", "master"}:
            # Follow previously promoted merge parents back to a dev push.
            # Every hop must identify the same qualified source tree.
            for _ in range(2 if branch == "master" else 1):
                source = commit(git("rev-parse", "--verify", f"{source}^2").strip())
                if git("rev-parse", "--verify", f"{source}^{{tree}}").strip() != base_tree:
                    return None
            branch = "dev"
        return source, branch, f"identical Git tree `{base_tree}`"
    if branch in {"dev", "js/dev"} and codeql_pins_only(base, candidate):
        return base, branch, "only existing CodeQL action pins changed"
    return None


def actions(path, **query):
    api = os.environ["GITHUB_API_URL"]
    repository = os.environ["GITHUB_REPOSITORY"]
    url = f"{api}/repos/{repository}/actions/{path}?{urllib.parse.urlencode(query)}"
    request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(request, timeout=8) as response:
        return json.load(response)


def prior_qualification(base, branch, repository, now):
    listing = actions("workflows/ci.yml/runs", event="push", head_sha=base,
                      branch=branch, per_page=100)
    runs = listing["workflow_runs"]
    if not runs or len(runs) != listing["total_count"]:
        return None

    run = max(runs, key=lambda entry: entry["run_number"])
    run_id, attempt = run["id"], run["run_attempt"]
    if (type(run_id) is not int or run_id < 1 or type(attempt) is not int or attempt < 1 or
            run["head_sha"] != base or run["head_branch"] != branch or
            run["head_repository"]["full_name"] != repository or run["event"] != "push" or
            run["status"] != "completed" or run["conclusion"] != "success"):
        return None

    completed = datetime.datetime.fromisoformat(run["updated_at"].replace("Z", "+00:00"))
    if not datetime.timedelta(0) <= now - completed <= datetime.timedelta(days=1):
        return None

    report = actions(f"runs/{run_id}/attempts/{attempt}/jobs", per_page=100)
    jobs = report["jobs"]
    if len(jobs) != report["total_count"]:
        return None
    passed = {job["name"] for job in jobs if job["conclusion"] == "success"}
    return (run_id, attempt) if QUALIFICATION_JOBS <= passed else None


def plan(environ, now):
    if environ["GITHUB_EVENT_NAME"] != "pull_request":
        return False, "Push, manual and reusable runs produce full qualification."
    try:
        # For a reusable job, GitHub identifies the calling workflow here.
        direct_workflow = f"{environ['GITHUB_REPOSITORY']}/.github/workflows/ci.yml@{environ['GITHUB_REF']}"
        if environ.get("GITHUB_WORKFLOW_REF") != direct_workflow:
            return False, "Full qualification applies outside the direct CI workflow."

        event = json.loads(Path(environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
        match = comparison(event, environ["GITHUB_SHA"], environ["GITHUB_REF"])
        if match is None:
            return False, "Full qualification applies to this target or change."
        base, branch, reason = match
        prior = prior_qualification(base, branch, environ["GITHUB_REPOSITORY"], now)
        if prior is None:
            return False, "No recent successful full qualification for the exact base."
        run, attempt = prior
        return True, (f"Verified {reason} for candidate `{environ['GITHUB_SHA']}`. "
                      f"Reusing push `{base}`, run `{run}` attempt `{attempt}`.")
    except (AttributeError, http.client.HTTPException, KeyError, OSError, TypeError,
            ValueError, subprocess.SubprocessError):
        return False, "Git or prior qualification evidence could not be verified."


if __name__ == "__main__":
    skip, detail = plan(os.environ, datetime.datetime.now(datetime.timezone.utc))
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
        summary.write(f"### CI change scope\n\n{detail}\n")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        output.write(f"skip_qualification={str(skip).lower()}\n")
