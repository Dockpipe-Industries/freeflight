"""Exercise registered Git checkouts over stdio, including live worker revocation."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from go_navigation import engine
from lsp_navigation import CLANGD, PIPE_COMPILER, PIPE_SERVER, capability, command, query
from navigation_client import GENERATED, configured_server


def git(directory, *arguments):
    """Use Git only to construct real repositories in the isolated test directory."""
    environment = os.environ.copy()
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE",
                 "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE"):
        environment.pop(name, None)

    subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.org",
                    "-c", "commit.gpgsign=false", *arguments], cwd=directory,
                   env=environment, check=True, capture_output=True)


def rewrite_marker(marker, contents):
    """Update an existing .git file without recreating Git for Windows' hidden file."""
    with marker.open("r+b") as stream:
        stream.write(contents)
        stream.truncate()


@unittest.skipUnless(shutil.which("git"), "Requires Git worktree support")
class Worktrees(unittest.TestCase):
    def setUp(self):
        GENERATED.mkdir(parents=True, exist_ok=True)
        temporary = tempfile.TemporaryDirectory(prefix="git fixture ", dir=GENERATED)
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.source = self.base / "source"
        self.repo = self.source / "some" / "nested" / "main"
        self.repo.mkdir(parents=True)
        self.first = self.base / "one José"
        self.second = self.base / "elsewhere" / "sub" / "two"

    def initialize(self, separate=False):
        options = ["--separate-git-dir", str(self.base / "custom metadata")] if separate else []
        git(self.repo, "init", *options)
        (self.repo / "go.mod").write_text("module example.org/fixture\n\ngo 1.23.0\n")
        for revision in (1, 2):
            padding = "\n" * revision
            (self.repo / "lib.go").write_text(
                "package fixture\n" + padding + "func Target() int { return 1 }\n"
                "func Use() int { return Target() }\n")
            (self.repo / "lib.cpp").write_text(
                padding + "int Target() { return 1; }\nint Use() { return Target(); }\n")
            git(self.repo, "add", ".")
            git(self.repo, "commit", "-m", f"revision {revision}")

    def add(self, client):
        client.ok("workspace.list")
        git(self.repo, "worktree", "add", "--detach", str(self.first), "HEAD~1")
        git(self.repo, "worktree", "add", "--detach", str(self.second), "HEAD")
        self.assertCountEqual(client.ok("workspace.discover")["linkedWorktrees"],
                              [str(self.first), str(self.second)])

    def denied(self, client, path):
        result = client.tool("workspace.open", root=str(path))
        self.assertTrue(result.get("isError"), result)

    def test_explicit_repository_precedes_broad_scan(self):
        self.initialize()
        git(self.repo, "worktree", "add", "--detach", str(self.first), "HEAD")
        resources = {"maxDirectoryEntries": 1}
        for roots, trusted in [(None, [self.source, self.repo]),
                               ([self.source], [self.repo]),
                               ([self.source, self.repo], [])]:
            with self.subTest(roots=roots, trusted=trusted):
                with configured_server(self.base, roots, trusted, {}, resources=resources) as client:
                    client.ok("workspace.open", root=str(self.first))
                    self.assertEqual(client.ok("workspace.discover")["linkedWorktrees"],
                                     [str(self.first)])

        # The same single entry cannot pay for both a broad walk and a registration.
        with configured_server(self.base, [self.source], [], {}, resources=resources) as client:
            self.assertEqual(client.ok("workspace.discover")["linkedWorktrees"], [])
            self.denied(client, self.first)

        # Explicit repositories also share the same limit in configuration order.
        sibling = self.source / "sibling"
        git(self.source, "init", str(sibling))
        git(sibling, "commit", "--allow-empty", "-m", "independent")
        git(sibling, "worktree", "add", "--detach", str(self.second), "HEAD")
        roots = [self.source, sibling, self.repo]
        with configured_server(self.base, roots, [], {}, resources=resources) as client:
            self.assertEqual(client.ok("workspace.discover")["linkedWorktrees"], [str(self.second)])
            self.denied(client, self.first)

    def test_fixture_ignores_inherited_git_locations(self):
        other = self.base / "other"
        git(self.base, "init", str(other))
        metadata = other / ".git"
        original_files = {path.relative_to(metadata) for path in metadata.rglob("*") if path.is_file()}
        inherited = {
            "GIT_DIR": str(metadata),
            "GIT_WORK_TREE": str(other),
            "GIT_COMMON_DIR": str(metadata),
            "GIT_INDEX_FILE": str(metadata / "index"),
            "GIT_OBJECT_DIRECTORY": str(metadata / "objects"),
        }
        with patch.dict(os.environ, inherited):
            self.initialize()
            git(self.repo, "worktree", "add", "--detach", str(self.first), "HEAD")
            self.assertEqual(os.environ["GIT_DIR"], str(metadata))

        self.assertTrue((self.repo / ".git" / "index").is_file())
        remaining_files = {path.relative_to(metadata) for path in metadata.rglob("*") if path.is_file()}
        self.assertEqual(remaining_files, original_files)
        self.assertEqual((self.first / "lib.cpp").read_bytes(), (self.repo / "lib.cpp").read_bytes())

    def test_nested_project_registration(self):
        self.initialize()
        with configured_server(self.base, [self.repo], [], {}) as client:
            self.add(client)
            child = self.first / "project"
            child.mkdir()
            client.ok("workspace.open", root=str(child))
            self.denied(client, self.first.parent)
            git(self.repo, "worktree", "remove", "--force", str(self.first))
            child.mkdir(parents=True)
            self.denied(client, child)
            active = client.ok("workspace.list")["workspaces"]
            self.assertNotIn(str(child), [item["root"] for item in active])

    @unittest.skipUnless(CLANGD, "Requires clangd")
    def test_shared_commands_and_independent_repository(self):
        self.initialize()
        other = self.base / "independent"
        git(self.base, "init", str(other))
        (other / "lib.cpp").write_text("\n" * 3 + "int Target() { return 3; }\nint Use() { return Target(); }\n")
        cache = self.base / "cache"
        engines = {"cpp": command("cpp", CLANGD, "auto", cache)}
        with configured_server(self.base, None, [self.repo, other], engines) as client:
            self.add(client)
            for owner in (self.repo, other):
                build = owner / "arbitrary" / "nested" / "configuration"
                build.mkdir(parents=True)
                source = str(owner / "lib.cpp")
                record = {"directory": str(build), "file": source,
                          "arguments": ["c++", "-I" + str(owner), "-c", source]}
                records = [record]
                if owner == self.repo:
                    # A namesake inside a different Git repository must never be rebased.
                    nested = owner / "nested"
                    git(owner, "init", str(nested))
                    for checkout in (nested, self.first / "nested", self.second / "nested"):
                        checkout.mkdir(exist_ok=True)
                        (checkout / "other.cpp").write_text("int Unrelated;\n")
                    foreign = str(nested / "other.cpp")
                    records.append({"directory": str(build), "file": foreign,
                                    "arguments": ["c++", "-c", foreign]})
                (build / "compile_commands.json").write_text(json.dumps(records))

            for root, line in [(self.first, 1), (self.second, 2), (other, 3), (self.first, 1)]:
                client.ok("workspace.open", root=str(root))
                capability(client, root, "cpp", "compilation-database")
                if root != other:
                    status = client.ok("engine.capabilities", root=str(root), language="cpp")
                    self.assertIn("Skipped 1", status["loadWarnings"][0])
                symbols = query(client, root, "cpp", "workspaceSymbols", query="Target", exact=True)
                declaration = {"file": "lib.cpp", "line": line, "character": 4}
                self.assertEqual(symbols["items"], [dict(declaration, name="Target")])
                use = {"file": "lib.cpp", "line": line + 1, "character": len("int Use() { return ")}
                self.assertEqual(query(client, root, "cpp", "definition", **use)["items"], [declaration])
                self.assertEqual(query(client, root, "cpp", "references", **declaration)["items"], [use])

            staged = list(cache.glob("*/compile_commands.json"))
            self.assertEqual(len(staged), 3)
            sources = set()
            for database in staged:
                record, = json.loads(database.read_text(encoding="utf-8"))
                source = Path(record["file"])
                sources.add(source.parent)
                self.assertEqual(record["arguments"], ["c++", "-I" + str(source.parent), "-c", str(source)])
            self.assertEqual(sources, {self.first, self.second, other})
            result = client.tool("semantic.query", language="cpp", root=str(self.first),
                                 operation="definition", arguments={"file": "../independent/lib.cpp"})
            self.assertTrue(result["isError"])

    @unittest.skipUnless(CLANGD and PIPE_SERVER and PIPE_COMPILER, "Requires clangd and PipeLang")
    def test_discovery_with_shared_toolchain(self):
        """Use the same startup settings for two checkouts created after initialization."""
        self.initialize()
        sdk = self.base / "sdk installation"
        headers = sdk / "sdk/pipeview/model/native/include"
        headers.mkdir(parents=True)
        (sdk / "modules/json/include").mkdir(parents=True)
        (headers / "fixture.hpp").write_text("constexpr int answer = 42;\n")
        library = sdk / "sdk/libraries/example/src"
        library.mkdir(parents=True)
        (library / "Value.pipe").write_text(
            "module Example.Library;\npublic model Class Value {\n"
            "    public int Read() { return 42; }\n}\n")
        engines = {
            "cpp": command("cpp", CLANGD, "auto", self.base / "cache", "--sdk", sdk),
            "pipelang": command("pipelang", PIPE_SERVER, PIPE_COMPILER, "auto", "--sdk", sdk),
        }
        with configured_server(self.base, None, [self.repo], engines) as client:
            self.add(client)
            for index, checkout in enumerate((self.first, self.second)):
                project = checkout / f"project{index}" / "src"
                project.mkdir(parents=True)
                entry = project / "Entry.pipe"
                entry.write_text("module Example.App;\nimport Example.Library;\n"
                                 "public model Class Entry {\n"
                                 "    public int Run() { var value = new Value(); return value.Read(); }\n}\n")
                host = project / "host.cpp"
                host.write_text('#include <fixture.hpp>\nint local = answer;\nint read() { return local; }\n')
                client.ok("workspace.open", root=str(checkout))
                capability(client, checkout, "cpp", "inferred-commands")
                capability(client, checkout, "pipelang", "discovered-import-closure")
                cpp = query(client, checkout, "cpp", "definition", file=str(host),
                            line=2, character=20, format="citations")
                self.assertEqual(cpp["items"], [f"project{index}/src/host.cpp:2"])
                pipe = query(client, checkout, "pipelang", "references", file=str(entry),
                             line=3, character=entry.read_text().splitlines()[3].index("Read"),
                             includeDeclaration=True, format="citations")
                self.assertEqual(pipe["items"], [f"project{index}/src/Entry.pipe:4"])
                self.denied(client, sdk)

    def test_membership(self):
        self.initialize()
        with configured_server(self.base, [self.source], [], {"go": [sys.executable]}) as client:
            self.add(client)
            client.ok("workspace.open", root=str(self.first))
            result = client.tool("engine.capabilities", root=str(self.first), language="go")
            self.assertEqual(result["structuredContent"]["error"]["code"], "go_workspace_not_trusted")
            unrelated = self.base / "other"
            git(self.base, "init", str(unrelated))
            self.denied(client, unrelated)
            forged = self.base / "copy"
            forged.mkdir()
            shutil.copyfile(self.first / ".git", forged / ".git")
            self.denied(client, forged)
            marker = self.first / ".git"
            original = marker.read_bytes()
            rewrite_marker(marker, (self.second / ".git").read_bytes())
            self.denied(client, self.first)
            rewrite_marker(marker, original)
            active = client.ok("workspace.list")["workspaces"]
            self.assertNotIn(str(self.first), [item["root"] for item in active])
            client.ok("workspace.open", root=str(self.first))
            git(self.repo, "worktree", "remove", str(self.first))
            self.first.mkdir()
            (self.first / ".git").write_bytes(original)
            self.denied(client, self.first)

    def test_direct_open_from_source_folder(self):
        self.initialize()
        with configured_server(self.base, None, [self.source], {}) as client:
            self.assertEqual(client.ok("workspace.list")["trustedRoots"], [str(self.source)])
            git(self.repo, "worktree", "add", "--detach", str(self.first), "HEAD")
            client.ok("workspace.open", root=str(self.first))
            listing = client.ok("workspace.list")
            self.assertEqual(listing["allowedRoots"], [str(self.source)])
            self.assertEqual(listing["trustedRoots"], [str(self.source)])
            self.denied(client, self.first.parent)
            client.ok("workspace.close", root=str(self.first))

    def test_relative_metadata_and_revocation(self):
        self.initialize()
        with configured_server(self.base, [self.repo], [self.repo], {}) as client:
            self.add(client)
            marker = self.first / ".git"
            registration = Path(marker.read_text(encoding="utf-8").removeprefix("gitdir: ").strip())
            backlink = registration / "gitdir"
            relative = os.path.relpath(registration, self.first)
            rewrite_marker(marker, f"gitdir: {relative}\n".encode("utf-8"))
            backlink.write_text(os.path.relpath(marker, registration) + "\n", encoding="utf-8")
            client.ok("workspace.open", root=str(self.first))
            (registration / "commondir").write_text(str(self.base), encoding="utf-8")
            self.denied(client, self.first)
            client.ok("workspace.open", root=str(self.second))

    def test_symlink_escape(self):
        self.initialize()
        with configured_server(self.base, [self.repo], [self.repo], {}) as client:
            self.add(client)
            client.ok("workspace.open", root=str(self.first))
            escaped = self.base / "outside"
            self.first.rename(escaped)
            try:
                self.first.symlink_to(escaped, target_is_directory=True)
            except OSError as error:
                self.skipTest(str(error))
            self.denied(client, self.first)
            self.denied(client, escaped)
            self.assertEqual(client.ok("workspace.discover")["linkedWorktrees"], [str(self.second)])

    def test_separate_git_directory(self):
        self.initialize(separate=True)
        with configured_server(self.base, [self.repo], [self.repo], {}) as client:
            self.add(client)
            client.ok("workspace.open", root=str(self.first))
            client.ok("workspace.close", root=str(self.first))
            client.ok("workspace.open", root=str(self.second))

    @unittest.skipUnless(CLANGD and os.environ.get("FREEFLIGHT_GO_GOPLS"),
                         "Requires the Go and clangd integration toolchains")
    def test_navigation(self):
        self.initialize(separate=True)
        engines = {"go": engine(self.base / "go cache"),
                   "cpp": command("cpp", CLANGD, "auto", self.base / "cpp cache")}
        with configured_server(self.base, None, [self.repo], engines) as client:
            self.add(client)
            for root in (self.first, self.second):
                record = {"directory": str(root), "file": "lib.cpp",
                          "arguments": ["c++", "-c", "lib.cpp"]}
                (root / "compile_commands.json").write_text(json.dumps([record]))
                client.ok("workspace.open", root=str(root))
            self.check_revision(client, self.first, 1)
            self.check_revision(client, self.second, 2)
            self.check_revision(client, self.first, 1)
            for language in engines:
                result = client.tool("semantic.query", root=str(self.first), language=language,
                                     operation="definition",
                                     arguments={"file": str(self.second / ("lib." + language)),
                                                "line": 0, "character": 0})
                self.assertIn("outside selected workspace", result["content"][0]["text"])
            git(self.repo, "worktree", "remove", "--force", str(self.first))
            for language in engines:
                result = client.tool("engine.capabilities", root=str(self.first), language=language)
                self.assertTrue(result.get("isError"), result)
            self.check_revision(client, self.second, 2)
            client.ok("workspace.close", root=str(self.second))
            self.assertEqual([item["root"] for item in client.ok("workspace.list")["workspaces"]],
                             [str(self.repo)])

    def check_revision(self, client, root, revision):
        for language, declaration, use in [("go", "func ", "func Use() int { return "),
                                           ("cpp", "int ", "int Use() { return ")]:
            file = "lib." + language
            line = revision + (language == "go")
            point = {"file": str(root / file), "line": line + 1, "character": len(use)}
            for operation, row, column in [("definition", line, len(declaration)),
                                           ("references", line + 1, len(use))]:
                result = client.ok("semantic.query", root=str(root), language=language,
                                   operation=operation, arguments=point)
                self.assertEqual(result, {"items": [{"file": file, "line": row,
                                                     "character": column}], "truncated": False})


if __name__ == "__main__":
    unittest.main()
