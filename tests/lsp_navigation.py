"""Exact fixture and real-source checks for optional LSP navigation engines."""
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import sys
import tempfile
import unittest

from navigation_client import GENERATED, REPO, configured_server, server

LSP_BUNDLE = os.environ.get("FREEFLIGHT_LSP_BUNDLE")
PIPE_SERVER = os.environ.get("FREEFLIGHT_PIPELANG_SERVER")
PIPE_COMPILER = os.environ.get("FREEFLIGHT_PIPELANG_COMPILER")
PIPE_TYPE_NAVIGATION = os.environ.get("FREEFLIGHT_PIPELANG_TYPE_NAVIGATION") == "1"
PIPESERVE = os.environ.get("FREEFLIGHT_PIPELANG_PIPESERVE")
PYRIGHT = os.environ.get("FREEFLIGHT_PYRIGHT")
CLANGD = os.environ.get("FREEFLIGHT_CLANGD")
DOCKPIPE = os.environ.get("FREEFLIGHT_GO_DOCKPIPE")
FREEFLIGHT_DATABASE = os.environ.get("FREEFLIGHT_CPP_TEST_DATABASE")


def locations(*items):
    return {"items": list(items), "truncated": False}


def command(language, *paths):
    if LSP_BUNDLE:
        lib = Path(LSP_BUNDLE).resolve() / "lib/freeflight"
        node = lib / "node" / ("node.exe" if os.name == "nt" else "bin/node")
        worker = lib / "lsp/worker.mjs"
        assert node.is_file() and worker.is_file(), (node, worker)
    else:
        node = shutil.which("node")
        assert node, "Node must be available on PATH"
        worker = REPO / "workers/lsp/worker.mjs"
    return [str(node), str(worker), language, *map(str, paths)]


def query(client, root, language, operation, **arguments):
    return client.ok("semantic.query", language=language, root=str(root),
                     operation=operation, arguments=arguments)


def position(root, file, line, character):
    return {"file": str(root / file), "line": line, "character": character,
            "format": "citations"}


def anchor(root, file, marker, symbol):
    with (root / file).open(encoding="utf-8") as source:
        for line, text in enumerate(source):
            if marker in text:
                character = len(text[:text.index(symbol)].encode("utf-16-le")) // 2
                return line, character
    raise AssertionError(f"Missing source anchor in {file}")


def capability(client, root, language, coverage):
    result = client.ok("engine.capabilities", root=str(root), language=language)
    assert result["operations"] == ["workspaceSymbols", "definition", "references"], result
    assert result["positionEncoding"] == "utf-16", result
    assert result["analysis"]["coverage"] == coverage, result


class LanguageNavigation(unittest.TestCase):
    def setUp(self):
        GENERATED.mkdir(parents=True, exist_ok=True)
        temp = tempfile.TemporaryDirectory(prefix="lsp-fixture-", dir=GENERATED)
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name).resolve()
        self.root = self.directory / "workspace"
        self.root.mkdir()

    def test_node_lsp_startup(self):
        entry = self.root / "Entry.pipe"
        entry.write_text("module Example;\n", encoding="utf-8")
        backend = self.directory / "server.cjs"
        backend.write_text(r"""
const parts = [];
let initialized = false;
process.stdin.on("data", (chunk) => {
  if (initialized)
    return;

  parts.push(chunk);
  const frame = Buffer.concat(parts);
  const header = frame.indexOf("\r\n\r\n");
  if (header < 0)
    return;

  const length = Number(frame.subarray(0, header).toString().split(": ")[1]);
  if (frame.length < header + 4 + length)
    return;

  const request = JSON.parse(frame.subarray(header + 4, header + 4 + length));
  const entry = new URL("Entry.pipe", request.params.rootUri + "/").href;
  if (request.method !== "initialize" || request.params.initializationOptions.entryUri !== entry)
    process.exit(3);

  initialized = true;
  const body = JSON.stringify({
    jsonrpc: "2.0", id: request.id, result: { capabilities: {
      positionEncoding: "utf-16", definitionProvider: true,
      referencesProvider: true, workspaceSymbolProvider: true,
    } },
  });
  process.stdout.write(`Content-Length: ${Buffer.byteLength(body)}\r\n\r\n${body}`);
});
""", encoding="utf-8")
        argv = command("pipelang", backend, Path(sys.executable).resolve(), entry, self.root)
        with server(self.directory, [self.root], [self.root], argv, "pipelang") as client:
            capability(client, self.root, "pipelang", "explicit-import-closure")

    def test_python_exit_reason(self):
        backend = self.directory / "exiting.cjs"
        backend.write_text('console.error("private diagnostic");\nprocess.exit(1);\n', encoding="utf-8")
        with server(self.directory, [self.root], [self.root], command("python", backend), "python") as client:
            result = client.tool("engine.capabilities", root=str(self.root), language="python")
            self.assertTrue(result["isError"])
            self.assertIn("Pyright exited with code 1", json.dumps(result))
            self.assertNotIn("private diagnostic", json.dumps(result))

    def test_untrusted_root_and_unavailable_backend(self):
        labels = ("cpp", "python", "pipelang")
        for language in labels:
            with self.subTest(language=language):
                argv = command(language, self.directory / "missing")
                with server(self.directory, [self.root], [], argv, language) as client:
                    result = client.tool("engine.capabilities", root=str(self.root), language=language)
                    self.assertIn("lsp_workspace_not_trusted", json.dumps(result))
                with server(self.directory, [self.root], [self.root], argv, language) as client:
                    result = client.tool("engine.capabilities", root=str(self.root), language=language)
                    self.assertIn("lsp_backend_unavailable", json.dumps(result))

    @unittest.skipUnless(PYRIGHT, "Set FREEFLIGHT_PYRIGHT to the pinned Pyright server module")
    def test_python_cross_module_identity(self):
        language = "python"
        library = self.root / "lib.py"
        library.write_text("def target(value: int) -> int:\n    return value\n", encoding="utf-8")
        application = self.root / "app.py"
        application.write_text("import lib\n\nvalue = lib.target(42)\n", encoding="utf-8")
        outside = self.directory / "outside.py"
        outside.write_text("def target():\n    pass\n", encoding="utf-8")

        with server(self.directory, [self.root], [self.root], command(language, PYRIGHT), language) as client:
            capability(client, self.root, language, "workspace-static-imports")
            lookup = query(client, self.root, language, "workspaceSymbols", query="target", format="citations")
            self.assertEqual(lookup, locations({"name": "target", "location": "lib.py:1"}))
            reference = position(self.root, "app.py", 2, 13)
            self.assertEqual(query(client, self.root, language, "definition", **reference),
                             locations("lib.py:1"))
            declaration = position(self.root, "lib.py", 0, 5)
            self.assertEqual(query(client, self.root, language, "references", **declaration),
                             locations("app.py:3"))
            with_declaration = query(client, self.root, language, "references",
                                     includeDeclaration=True, **declaration)
            self.assertCountEqual(with_declaration["items"], ["lib.py:1", "app.py:3"])
            application.write_text("import lib\n\nvalue = 42\n", encoding="utf-8")
            self.assertEqual(query(client, self.root, language, "references", **declaration), locations())
            rejected = client.tool("semantic.query", root=str(self.root), language=language,
                                   operation="definition", arguments={"file": str(outside), "line": 0, "character": 6})
            self.assertTrue(rejected["isError"], rejected)

    def write_cpp_database(self, build, source, working_directory=None):
        """Write an out-of-source command with a file relative to its working directory."""
        build.mkdir(parents=True, exist_ok=True)
        directory = working_directory or build
        relative = os.path.relpath(source, directory)
        record = {
            "directory": str(directory),
            "file": relative,
            "arguments": ["c++", "-c", relative],
        }
        database = build / "compile_commands.json"
        database.write_text(json.dumps([record]), encoding="utf-8")
        return database

    def assert_cpp_failure(self, message, database="auto", *associations):
        """Selection errors must reach MCP before the backend starts."""
        argv = command("cpp", Path(sys.executable).resolve(), database, self.directory / "cache", *associations)
        with server(self.directory, [self.root], [self.root], argv, "cpp") as client:
            result = client.tool("engine.capabilities", root=str(self.root), language="cpp")
            self.assertTrue(result["isError"])
            error = result["structuredContent"]["error"]
            self.assertEqual(error["code"], "lsp_backend_unavailable")
            self.assertIn(message, error["message"])

    @unittest.skipUnless(CLANGD, "Requires clangd")
    def test_cpp_container_and_monorepo(self):
        external = self.directory / "external"
        external.mkdir()
        source = self.root / "unit.cpp"
        source.write_text("int Mounted() { return 2; }\n")
        foreign = PurePosixPath("/") / self.directory.name
        container_source = foreign / "sources"
        container_build = foreign / "artifacts"
        unit = str(container_source / source.name)
        record = {"directory": str(container_build), "file": unit,
                  "command": f'c++ -I"{container_source}" -c "{unit}"'}
        database = external / "compile_commands.json"
        database.write_text(json.dumps([record]))
        cache = self.directory / "cache"
        argv = command("cpp", CLANGD, "auto", cache, "--container", self.root, external,
                       container_source, container_build)
        with server(self.directory, [self.root], [self.root], argv, "cpp") as client:
            capability(client, self.root, "cpp", "compilation-database")
            symbols = query(client, self.root, "cpp", "workspaceSymbols", query="Mounted", exact=True)
            self.assertEqual(symbols["items"], [{"name": "Mounted", "file": source.name,
                                                 "line": 0, "character": 4}])
            staged, = cache.glob("*/compile_commands.json")
            command_record, = json.loads(staged.read_text(encoding="utf-8"))
            self.assertEqual(command_record["directory"], str(external))
            self.assertEqual(command_record["arguments"], ["c++", "-I" + str(self.root), "-c", str(source)])

        for symbol in ("Left", "Right"):
            module = self.root / symbol
            module.mkdir()
            unit = module / "unit.cpp"
            unit.write_text(f"int {symbol}() {{ return 1; }}\n")
            self.write_cpp_database(module / "artifacts" / "variant", unit)
        argv = command("cpp", CLANGD, "auto", cache)
        with server(self.directory, [self.root], [self.root], argv, "cpp") as client:
            for symbol in ("Left", "Right"):
                result = query(client, self.root, "cpp", "workspaceSymbols", query=symbol, exact=True)
                self.assertEqual(result["items"], [{"name": symbol, "file": f"{symbol}/unit.cpp",
                                                    "line": 0, "character": 4}])

    @unittest.skipUnless(CLANGD, "Requires clangd")
    def test_cpp_inferred_commands_and_reload(self):
        source = self.root / "project" / "app.cpp"
        source.parent.mkdir()
        include = self.root / "include"
        include.mkdir()
        (include / "fixture.hpp").write_text("inline int Target() { return 42; }\n")
        source.write_text('#include <fixture.hpp>\nint Use() { return Target(); }\n')
        cache = self.directory / "cache"
        argv = command("cpp", CLANGD, "auto", cache)
        with server(self.directory, [self.root], [self.root], argv, "cpp") as client:
            capability(client, self.root, "cpp", "inferred-commands")
            status = client.ok("engine.capabilities", root=str(self.root), language="cpp")
            self.assertTrue(status["degradedFidelity"])
            use = position(self.root, "project/app.cpp", 1, 19)
            self.assertEqual(query(client, self.root, "cpp", "definition", **use),
                             locations("include/fixture.hpp:1"))
            self.assertFalse((self.root / "compile_commands.json").exists())
            self.write_cpp_database(self.root / "build", source)
            client.ok("workspace.open", root=str(self.root), reload=True)
            capability(client, self.root, "cpp", "compilation-database")

    def test_discovery_boundaries(self):
        nested = self.root / "nested"
        nested.mkdir()
        (nested / ".git").mkdir()
        executable = Path(sys.executable).resolve()
        for language, suffix, message in [("cpp", "cpp", "No compile commands"),
                                          ("pipelang", "pipe", "No PipeLang source")]:
            with self.subTest(language=language):
                (nested / ("Hidden." + suffix)).touch()
                if os.name != "nt":
                    outside = self.directory / ("outside." + suffix)
                    outside.touch()
                    (self.root / outside.name).symlink_to(outside)
                if language == "cpp":
                    argv = command(language, executable, "auto", self.directory / "cache")
                else:
                    argv = command(language, executable, executable)
                engines = {language: argv}
                with configured_server(self.directory, [self.root], [self.root], engines) as client:
                    result = client.tool("engine.capabilities", root=str(self.root), language=language)
                    self.assertIn(message, result["structuredContent"]["error"]["message"])
                limits = {"maxDirectoryEntries": 1}
                with configured_server(self.directory, [self.root], [self.root], engines,
                                       resources=limits) as client:
                    result = client.tool("engine.capabilities", root=str(self.root), language=language)
                    self.assertIn("entry limit", result["structuredContent"]["error"]["message"])

    def test_cpp_missing_foreign_and_ambiguous_builds(self):
        self.assert_cpp_failure("CMAKE_EXPORT_COMPILE_COMMANDS")
        source = self.root / "main.cpp"
        source.write_text("int main() {}\n", encoding="utf-8")
        self.assert_cpp_failure("Configured compilation database missing", self.directory / "absent.json")
        container = self.directory / "unmounted"
        self.write_cpp_database(self.root / "build", source, container)
        self.assert_cpp_failure("container-only")

        self.write_cpp_database(self.root / "build", source)
        stale = self.write_cpp_database(self.directory / "stale", self.directory / "main.cpp")
        self.assert_cpp_failure("No usable in-workspace sources", stale)
        self.write_cpp_database(self.root / "out/build/debug", source)
        self.assert_cpp_failure("Multiple matching")
        self.assert_cpp_failure("missing", "auto", self.root, self.directory / "removed")
        self.assert_cpp_failure("only one", "auto", self.root, self.root / "build",
                                self.root, self.root / "out/build/debug")

    @unittest.skipIf(os.name == "nt", "Creating symlinks requires Windows privileges")
    def test_cpp_discovery_rejects_symlink_escapes(self):
        outside = self.directory / "outside.cpp"
        outside.write_text("int other;\n", encoding="utf-8")
        link = self.root / "link.cpp"
        link.symlink_to(outside)
        self.write_cpp_database(self.root / "build", link)
        self.assert_cpp_failure("No usable in-workspace sources")

        # Lexically collapsing alias/.. would incorrectly select the local namesake.
        (self.root / "outside.cpp").write_text("int local;\n", encoding="utf-8")
        alias = self.root / "alias"
        alias.symlink_to(self.directory / "nested", target_is_directory=True)
        (self.directory / "nested").mkdir()
        record = {
            "directory": str(self.root),
            "file": "alias/../outside.cpp",
            "arguments": ["c++", "-c", "alias/../outside.cpp"],
        }
        database = self.root / "build" / "compile_commands.json"
        database.write_text(json.dumps([record]), encoding="utf-8")
        self.assert_cpp_failure("No usable in-workspace sources")

        external = self.write_cpp_database(self.directory / "external", outside)
        (self.root / "compile_commands.json").symlink_to(external)
        self.assert_cpp_failure("external build explicitly")

    @unittest.skipUnless(CLANGD, "Set FREEFLIGHT_CLANGD to the pinned clangd executable")
    def test_cpp_managed_worktrees(self):
        parent = self.directory / "sessions"
        first = parent / "one" / "workspace"
        second = parent / "two" / "workspace"
        for root, symbol in [(first, "firstTarget"), (second, "secondTarget")]:
            root.mkdir(parents=True)
            (root / "lib.cpp").write_text(f"int {symbol}() {{ return 1; }}\n", encoding="utf-8")

        # The root copy belongs to a different checkout with the same relative filename.
        self.write_cpp_database(first, second / "lib.cpp")
        self.write_cpp_database(first / "out/build/debug", first / "lib.cpp")
        external = self.directory / "external build"
        source = second / "lib.cpp"
        if os.name != "nt":
            alias = self.directory / "alias"
            alias.symlink_to(second, target_is_directory=True)
            source = alias / "lib.cpp"
        self.write_cpp_database(external, source)
        argv = command("cpp", CLANGD, "auto", self.directory / "cache", second, external)
        with server(self.directory, [parent], [parent], argv, "cpp") as client:
            for root, symbol in [(first, "firstTarget"), (second, "secondTarget")]:
                client.ok("workspace.open", root=str(root))
                capability(client, root, "cpp", "compilation-database")
                result = query(client, root, "cpp", "workspaceSymbols", query=symbol,
                               exact=True, format="citations")
                self.assertEqual(result, locations({"name": symbol, "location": "lib.cpp:1"}))

    @unittest.skipUnless(CLANGD, "Set FREEFLIGHT_CLANGD to the pinned clangd executable")
    def test_cpp_cross_translation_unit_index(self):
        language = "cpp"
        include = self.root / "include" / "project"
        include.mkdir(parents=True)
        (include / "api.hpp").write_text("int target(int value);\n", encoding="utf-8")
        adapter = '#include <project/api.hpp>\ninline int adapt() { return target(42); }\n'
        (self.root / "adapter.hpp").write_text(adapter, encoding="utf-8")
        (self.root / "lib.cpp").write_text('#include <project/api.hpp>\nint target(int value) { return value; }\n',
                                           encoding="utf-8")
        (self.root / "app.cpp").write_text('#include "adapter.hpp"\nint main() { return target(adapt()); }\n',
                                           encoding="utf-8")
        outside = self.directory / "outside.hpp"
        outside.write_text(adapter, encoding="utf-8")
        database = self.directory / "compile_commands.json"
        compiler = "/compiler-is-not-launched/c++"
        database.write_text(json.dumps([
            {"directory": str(self.root), "file": str(file),
             "arguments": [compiler, "-std=c++17", "-I", "include", "-c", str(file)]}
            for file in sorted(self.root.glob("*.cpp"))
        ]), encoding="utf-8")
        argv = command(language, CLANGD, database, self.directory / "cache")
        with server(self.directory, [self.root], [self.root], argv, language) as client:
            capability(client, self.root, language, "compilation-database")
            line, character = anchor(self.root, "adapter.hpp", "return target(", "target")
            header_call = position(self.root, "adapter.hpp", line, character)
            self.assertEqual(query(client, self.root, language, "definition",
                                   **{**header_call, "format": "positions"}),
                             locations({"file": "lib.cpp", "line": 1, "character": 4}))

            lookup = query(client, self.root, language, "workspaceSymbols", query="target", format="citations")
            self.assertEqual(lookup, locations({"name": "target", "location": "lib.cpp:2"}))
            self.assertEqual(query(client, self.root, language, "definition",
                                   **position(self.root, "app.cpp", 1, 21)), locations("lib.cpp:2"))
            declaration = position(self.root, "lib.cpp", 1, 5)
            references = query(client, self.root, language, "references", **declaration)
            self.assertCountEqual(references["items"], ["adapter.hpp:2", "app.cpp:2"])
            self.assertFalse(references["truncated"])

            denied_file = client.tool("semantic.query", root=str(self.root), language=language,
                                      operation="definition", arguments={**header_call, "file": str(outside)})
            self.assertTrue(denied_file["isError"], denied_file)
            self.assertIn("outside startup-authorized workspace roots", json.dumps(denied_file))
            denied = client.tool("semantic.query", root=str(self.root), language=language,
                                 operation="references", arguments={**declaration, "scope": ".."})
            self.assertIn("lsp_invalid_query", json.dumps(denied))
            self.assertEqual(query(client, self.root, language, "references", **declaration), references)
        self.assertFalse((self.root / ".cache").exists())

    @unittest.skipUnless(PIPE_SERVER and PIPE_COMPILER, "Set both PipeLang tool paths")
    def test_pipelang_discovered_project(self):
        project = self.root / "workflow" / "assets"
        sources = project / "src"
        sources.mkdir(parents=True)
        (project / "CMakeLists.txt").write_text(
            'message(FATAL_ERROR "Discovery must never execute this file")\n'
            'add_custom_target(example COMMAND tool --project-entry Checks.pipe)\n')
        (sources / "Api.pipe").write_text(
            "module Example.Api;\npublic model Class Value {\n"
            "    public int Read() { return 3; }\n}\n")
        entry = sources / "Checks.pipe"
        entry.write_text("module Example.App;\nimport Example.Api;\npublic model Class Checks {\n"
                         "    public int Run() { var value = new Value(); return value.Read(); }\n}\n")
        argv = command("pipelang", PIPE_SERVER, PIPE_COMPILER)
        with server(self.directory, [self.root], [self.root], argv, "pipelang") as client:
            capability(client, self.root, "pipelang", "discovered-import-closure")
            symbols = query(client, self.root, "pipelang", "workspaceSymbols", query="Run",
                            exact=True, format="citations")
            self.assertEqual(symbols, locations({"name": "Run", "location": "workflow/assets/src/Checks.pipe:4"}))
            call = position(self.root, entry, 3, entry.read_text().splitlines()[3].index("Read"))
            self.assertEqual(query(client, self.root, "pipelang", "definition", **call),
                             locations("workflow/assets/src/Api.pipe:3"))
            self.assertEqual(query(client, self.root, "pipelang", "references", **call),
                             locations("workflow/assets/src/Checks.pipe:4"))

    @unittest.skipUnless(PIPE_SERVER and PIPE_COMPILER, "Set both PipeLang tool paths")
    def test_pipelang_import_closure(self):
        language = "pipelang"
        library = self.root / "Lib.pipe"
        entry = self.root / "Entry.pipe"
        library.write_text("module Example.Library;\npublic model Class Value {\n"
                           "    public int Read() { return 3; }\n}\n", encoding="utf-8")
        entry.write_text("module Example.App;\nimport Example.Library;\npublic model Class Entry {\n"
                         "    public int Run() { var value = new Value(); return value.Read(); }\n}\n",
                         encoding="utf-8")
        argv = command(language, PIPE_SERVER, PIPE_COMPILER, entry, self.root)
        with server(self.directory, [self.root], [self.root], argv, language) as client:
            capability(client, self.root, language, "explicit-import-closure")
            lookup = query(client, self.root, language, "workspaceSymbols", query="Read", format="citations")
            self.assertEqual(lookup, locations({"name": "Read", "location": "Lib.pipe:3"}))
            character = entry.read_text(encoding="utf-8").splitlines()[3].index("Read")
            call = position(self.root, "Entry.pipe", 3, character)
            self.assertEqual(query(client, self.root, language, "definition", **call), locations("Lib.pipe:3"))
            self.assertEqual(query(client, self.root, language, "references", **call,
                                   includeDeclaration=True), locations("Entry.pipe:4", "Lib.pipe:3"))

    def check_pipelang_interface(self, root, entry, declaration, source, markers):
        language = "pipelang"
        argv = command(language, PIPE_SERVER, PIPE_COMPILER, root / entry, root / source)
        name = "IHttpApplication"
        declaration_line, declaration_character = anchor(root, declaration, f"Interface {name}", name)
        declaration_point = {"file": declaration, "line": declaration_line, "character": declaration_character}
        uses = [anchor(root, entry, marker, name) for marker in markers]
        expected_uses = [{"file": entry, "line": line, "character": character} for line, character in uses]
        with server(self.directory, [root], [root], argv, language) as client:
            capability(client, root, language, "explicit-import-closure")
            symbols = query(client, root, language, "workspaceSymbols", query=name, exact=True)
            self.assertEqual(symbols, locations({**declaration_point, "name": name}))
            for line, character in uses:
                target = {"file": str(root / entry), "line": line, "character": character}
                with self.subTest(operation="definition", file=entry, line=line + 1):
                    self.assertEqual(query(client, root, language, "definition", **target),
                                     locations(declaration_point))

            points = [(entry, line, character) for line, character in uses]
            points.append((declaration, declaration_line, declaration_character))
            for file, line, character in points:
                target = {"file": str(root / file), "line": line, "character": character}
                for include_declaration in (False, True):
                    with self.subTest(operation="references", file=file, line=line + 1,
                                      include_declaration=include_declaration):
                        expected = list(expected_uses)
                        if include_declaration:
                            expected.append(declaration_point)
                        result = query(client, root, language, "references", **target,
                                       includeDeclaration=include_declaration)
                        self.assertCountEqual(result["items"], expected)
                        self.assertFalse(result["truncated"])

    @unittest.skipUnless(PIPE_SERVER and PIPE_COMPILER and PIPE_TYPE_NAVIGATION,
                         "Set both PipeLang tool paths and FREEFLIGHT_PIPELANG_TYPE_NAVIGATION=1")
    def test_pipelang_imported_interface(self):
        declaration = self.root / "IHttpApplication.pipe"
        declaration.write_text("""module Example.Http;
public Interface IHttpApplication {
    Result<int,string> Handle(int request);
}
""", encoding="utf-8")
        entry = self.root / "Server.pipe"
        entry.write_text("""module Example.Hosting;
import Example.Http;

public model Class Server {
    private IHttpApplication application;

    public Server(IHttpApplication app) {
        application = app;
    }
}
""", encoding="utf-8")
        self.check_pipelang_interface(self.root, entry.name, declaration.name, ".",
                                     ("IHttpApplication application", "IHttpApplication app)"))

    @unittest.skipUnless(PIPE_SERVER and PIPE_COMPILER and PIPESERVE,
                         "Set both PipeLang tool paths and FREEFLIGHT_PIPELANG_PIPESERVE")
    def test_pipelang_pipeserve_interface(self):
        self.check_pipelang_interface(Path(PIPESERVE).resolve(), "src/Hosting/Server.pipe",
                                     "src/Http/IHttpApplication.pipe", "src",
                                     ("IHttpApplication application", "IHttpApplication app,"))

    @unittest.skipUnless(PIPE_SERVER and PIPE_COMPILER and DOCKPIPE, "Set both PipeLang paths and the DockPipe root")
    def test_pipelang_dockpipe_workflow(self):
        language = "pipelang"
        root = Path(DOCKPIPE).resolve()
        entry = "workflows/test/sdk-pipelang/assets/harness/src/Entry.pipe"
        definition = "src/lib/sdkassets/pipelang/src/Client.pipe"
        argv = command(language, PIPE_SERVER, PIPE_COMPILER, root / entry,
                       (root / entry).parent, (root / definition).parent)
        with server(self.directory, [root], [root], argv, language) as client:
            capability(client, root, language, "explicit-import-closure")
            target = position(root, entry, 12, 32)
            self.assertEqual(query(client, root, language, "definition", **target), locations(f"{definition}:42"))
            known = [f"{entry}:{line}" for line in (13, 29, 37, 46, 130, 134)]
            self.assertEqual(query(client, root, language, "references", **target), locations(*known))

    @unittest.skipUnless(CLANGD and FREEFLIGHT_DATABASE, "Set the clangd path and FreeFlight compile database")
    def test_cpp_freeflight_core(self):
        language = "cpp"
        caller = "src/main.cpp"
        target = "src/server.cpp"
        argv = command(language, CLANGD, FREEFLIGHT_DATABASE, self.directory / "cache")
        line, character = anchor(REPO, caller, "server.call(", "call(")
        declaration_line, declaration_character = anchor(REPO, target, "Server::call(", "call(")
        with server(self.directory, [REPO], [REPO], argv, language) as client:
            self.assertEqual(query(client, REPO, language, "definition",
                                   **position(REPO, caller, line, character)),
                             locations(f"{target}:{declaration_line + 1}"))
            self.assertEqual(query(client, REPO, language, "references", scope=caller,
                                   **position(REPO, target, declaration_line, declaration_character)),
                             locations(f"{caller}:{line + 1}"))

    @unittest.skipUnless(PYRIGHT, "Set the Pyright language-server path")
    def test_python_freeflight_packaging(self):
        language = "python"
        root = REPO / "workflows/package.native/assets"
        caller = "test_pe_imports.py"
        target = "pe_imports.py"
        line, character = anchor(root, caller, "from pe_imports import", "verify_core_runtime")
        declaration_line, declaration_character = anchor(root, target, "def verify_core_runtime", "verify_core_runtime")
        argv = command(language, PYRIGHT)
        with server(self.directory, [root], [root], argv, language) as client:
            self.assertEqual(query(client, root, language, "definition",
                                   **position(root, caller, line, character)),
                             locations(f"{target}:{declaration_line + 1}"))
            found = query(client, root, language, "references", scope=caller,
                          **position(root, target, declaration_line, declaration_character))
            self.assertIn(f"{caller}:{line + 1}", found["items"])
            self.assertFalse(found["truncated"])


if __name__ == "__main__":
    unittest.main()
