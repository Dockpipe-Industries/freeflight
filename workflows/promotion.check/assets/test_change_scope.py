# SPDX-License-Identifier: Apache-2.0
import datetime
import http.client
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import yaml

from change_scope import CODEQL, QUALIFICATION_JOBS, comparison, plan, prior_qualification


class WorkflowTests(unittest.TestCase):
    def test_scope_report_cannot_gate_qualification(self):
        workflow = Path(__file__).resolve().parents[3] / ".github/workflows/ci.yml"
        jobs = yaml.safe_load(workflow.read_text(encoding="utf-8"))["jobs"]
        self.assertNotIn("outputs", jobs["change-scope"])
        for job in ("static-bootstrap", "qualify", "site"):
            with self.subTest(job=job):
                self.assertEqual(jobs[job]["needs"], "promotion-policy")
                self.assertNotIn("if", jobs[job])


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        previous = Path.cwd()
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        os.chdir(temporary.name)
        self.addCleanup(os.chdir, previous)
        self.git("init", "--quiet")
        self.git("config", "user.name", "CI fixture")
        self.git("config", "user.email", "ci@example.invalid")
        Path(CODEQL).parent.mkdir(parents=True)
        self.workflow = f"  - uses: github/codeql-action/init@{'1' * 40} # v4.39.4\n"
        Path(CODEQL).write_text(self.workflow, encoding="utf-8")
        self.base = self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", *args], text=True, timeout=10).strip()

    def commit(self):
        self.git("add", ".")
        self.git("commit", "--quiet", "--allow-empty", "-m", "CI fixture")
        return self.git("rev-parse", "HEAD")

    def candidate(self):
        head = self.commit()
        tree = self.git("rev-parse", "HEAD^{tree}")
        candidate = self.git("commit-tree", tree, "-p", self.base, "-p", head, "-m", "Pull request merge")
        self.git("checkout", "--quiet", "--detach", candidate)
        event = {"number": 12, "pull_request": {
            "base": {"ref": "dev", "sha": self.base}, "head": {"sha": head},
        }}
        return event, candidate, "refs/pull/12/merge"

    def test_identical_tree_with_different_history(self):
        self.assertIn("identical Git tree", comparison(*self.candidate())[2])

    def test_codeql_pins_only(self):
        Path(CODEQL).write_text(self.workflow.replace("1" * 40, "2" * 40), encoding="utf-8")
        self.assertIn("only existing CodeQL action pins changed", comparison(*self.candidate())[2])

    def test_codeql_workflow_logic_change_requires_qualification(self):
        Path(CODEQL).write_text(self.workflow + "    if: false\n", encoding="utf-8")
        self.assertIsNone(comparison(*self.candidate()))

    def test_package_or_workflow_input_change_requires_qualification(self):
        Path("package-lock.json").write_text("{}\n", encoding="utf-8")
        self.assertIsNone(comparison(*self.candidate()))

    def test_changed_staging_tree_stays_full(self):
        Path(CODEQL).write_text(self.workflow.replace("1" * 40, "2" * 40), encoding="utf-8")
        event, candidate, ref = self.candidate()
        event["pull_request"]["base"]["ref"] = "staging"
        self.assertIsNone(comparison(event, candidate, ref))

    def test_identical_staging_tree_resolves_prior_dev_source(self):
        dev = self.commit()
        tree = self.git("rev-parse", "HEAD^{tree}")
        self.base = self.git("commit-tree", tree, "-p", self.base, "-p", dev, "-m", "Prior promotion")
        self.git("checkout", "--quiet", "--detach", self.base)
        event, candidate, ref = self.candidate()
        event["pull_request"]["base"]["ref"] = "staging"
        self.assertEqual(comparison(event, candidate, ref)[:2], (dev, "dev"))

    def test_checkout_and_exact_merge_parents_are_required(self):
        event, candidate, ref = self.candidate()
        event["pull_request"]["head"]["sha"] = self.base
        with self.assertRaises(ValueError):
            comparison(event, candidate, ref)


class ReceiptTests(unittest.TestCase):
    now = datetime.datetime(2026, 12, 3, 5, tzinfo=datetime.timezone.utc)

    def setUp(self):
        self.run = {
            "id": 321, "run_attempt": 2, "run_number": 8, "head_sha": "c" * 40,
            "head_branch": "dev", "head_repository": {"full_name": "owner/project"},
            "event": "push", "status": "completed", "conclusion": "success",
            "updated_at": "2026-12-03T04:00:00Z",
        }
        self.jobs = [{"name": name, "conclusion": "success"} for name in sorted(QUALIFICATION_JOBS)]

    def lookup(self):
        listing = {"total_count": 1, "workflow_runs": [self.run]}
        report = {"total_count": len(self.jobs), "jobs": self.jobs}
        with patch("change_scope.actions", side_effect=[listing, report]):
            return prior_qualification("c" * 40, "dev", "owner/project", self.now)

    def test_reuses_the_exact_successful_attempt(self):
        self.assertEqual(self.lookup(), (321, 2))

    def test_skipped_job_is_not_prior_qualification(self):
        self.jobs[0]["conclusion"] = "skipped"
        self.assertIsNone(self.lookup())

    def test_stale_or_wrong_receipt_is_not_reused(self):
        for key, value in (("updated_at", "2026-12-01T04:00:00Z"),
                           ("head_sha", "d" * 40), ("conclusion", "failure")):
            with self.subTest(field=key), patch.dict(self.run, {key: value}):
                self.assertIsNone(self.lookup())

    def test_manual_push_and_reusable_workflows_stay_full(self):
        for name in ("workflow_dispatch", "workflow_call", "push"):
            with self.subTest(event=name):
                self.assertFalse(plan({"GITHUB_EVENT_NAME": name}, self.now)[0])

    def test_reusable_pull_request_caller_stays_full(self):
        environ = {"GITHUB_EVENT_NAME": "pull_request", "GITHUB_REF": "refs/pull/12/merge",
                   "GITHUB_REPOSITORY": "owner/project",
                   "GITHUB_WORKFLOW_REF": "owner/project/.github/workflows/caller.yml@refs/pull/12/merge"}
        with patch("change_scope.comparison") as compare:
            self.assertFalse(plan(environ, self.now)[0])
            compare.assert_not_called()

    def test_receipt_api_failure_stays_full(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "event.json"
            path.write_text(json.dumps({}), encoding="utf-8")
            environ = {"GITHUB_EVENT_NAME": "pull_request", "GITHUB_EVENT_PATH": str(path),
                       "GITHUB_SHA": "c" * 40, "GITHUB_REF": "refs/pull/12/merge",
                       "GITHUB_REPOSITORY": "owner/project",
                       "GITHUB_WORKFLOW_REF": "owner/project/.github/workflows/ci.yml@refs/pull/12/merge"}
            for failure in (OSError("network unavailable"), http.client.IncompleteRead(b"{}", 1)):
                with self.subTest(failure=type(failure).__name__), \
                        patch("change_scope.comparison", return_value=("c" * 40, "dev", "fixture")), \
                        patch("change_scope.actions", side_effect=failure) as lookup:
                    self.assertFalse(plan(environ, self.now)[0])
                    lookup.assert_called_once()


if __name__ == "__main__":
    unittest.main()
