# Internal Python, C++, and PipeLang engines

One FreeFlight instance can register these optional project engines alongside
Go, C#, JavaScript, and TypeScript. Each engine uses the existing C++ MCP
authorization, discovery, request limits, cancellation, and process custody.
A single Node worker translates requests for the selected backend through the
same bounded stdio transport used by Go. The backends own language semantics.

## Startup configuration

Use Node 22 or later. Configure each backend with absolute paths. Every project
root must have an explicit startup `trustedRoots` entry or be a descendant of
one. The following is an `engines` map fragment for an operator-owned FreeFlight
configuration. An explicit map replaces the bundled map, so include the
entries for any other engines used by that server.

```json
{
  "python": [
    "/runtime/bin/node",
    "/freeflight/workers/lsp/worker.mjs",
    "python",
    "/runtime/pyright/langserver.index.js"
  ],
  "cpp": [
    "/runtime/bin/node",
    "/freeflight/workers/lsp/worker.mjs",
    "cpp",
    "/runtime/clangd/bin/clangd",
    "/build/workspace/compile_commands.json",
    "/cache/freeflight/clangd"
  ],
  "pipelang": [
    "/runtime/bin/node",
    "/freeflight/workers/lsp/worker.mjs",
    "pipelang",
    "/runtime/pipelang/language-server.js",
    "/runtime/pipelang/bin/pipelang-modelc",
    "/workspace/workflow/src/Entry.pipe",
    "/workspace/workflow/src",
    "/workspace/sdk/src"
  ]
}
```

Call `workspace.open` on the desired root and then `engine.capabilities`.
Native bundles include the adapter at `lib/freeflight/lsp/worker.mjs` alongside
the bundled Node runtime. Point the configuration at both files in the same
installation. These engines are opt-in and use operator-provisioned backends.
Keep the LSP worker directory intact when updating an existing installation.

| Engine | Coverage and prerequisites |
| --- | --- |
| Python | Pyright's tracked source workspace and static imports. Use the published Node language-server module with its package and built-in typeshed intact. The adapter supplies no usable interpreter and isolates executable search. Dynamic imports and interpreter-dependent dependencies have limited coverage. [Pyright import resolution](https://github.com/microsoft/pyright/blob/main/docs/import-resolution.md) |
| C++ | clangd's index for a pinned or explicitly auto-discovered compilation database. Supply all generated headers, compile options, and system include paths needed by the selected toolchain. The worker copies in-root compile units into the configured writable cache. It disables clangd config discovery and compiler probing. [clangd compile commands](https://clangd.llvm.org/design/compile-commands) |
| PipeLang | Ordinary-model semantics for the listed `.pipe` source roots and the entry's import closure. Configure the owning compiler's headless editor server and a compatible installed `pipelang-modelc`. Select one entry file and up to sixteen source roots, all within the authorized workspace. [PipeLang assessment](../../docs/go-navigation.md#what-pipelang-already-exposes) |

## Selecting a compilation database for each C++ workspace

The absolute database path above pins one file for all roots. To discover local
builds across trusted worktrees, set that argument to `"auto"` once. For an
external build, append the exact workspace root and build directory after the
cache. This example discovers local builds except for one named checkout.

```json
{
  "cpp": [
    "/runtime/bin/node",
    "/freeflight/workers/lsp/worker.mjs",
    "cpp",
    "/runtime/clangd/bin/clangd",
    "auto",
    "/cache/freeflight/clangd",
    "/sources/example",
    "/builds/example-debug"
  ]
}
```

- Up to 16 absolute root and build directory pairs can accompany either mode.
  A canonical root match selects that directory's `compile_commands.json`.
  Duplicate matches and missing pinned databases fail. Associations grant no
  access or trust. Only startup configuration can set them.
- Enable `auto` only for trusted projects whose build metadata you accept.
  It checks the workspace root, `bin/.local/build`, `build`, `out/build` and
  immediate child directories of the last two (256 entries per directory,
  eight distinct databases, 32 MiB combined). It never searches parents.
  Discovered databases must resolve inside the workspace. Use an explicit
  association for external builds, including external symlink targets.
- Exactly one database must contain usable commands. Empty or stale databases
  with no matching files are skipped during discovery. Invalid databases and
  multiple matches require correction or an explicit selection. Matching paths
  cannot establish whether flags or generated headers are current.
- Configure the selected checkout with a CMake generator that exports commands
  (for example Ninja with `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`). Generate required
  headers separately. FreeFlight does not configure or build the project.
  Relative files resolve against each command's directory. Only regular source
  files resolving inside this workspace with existing working directories are
  staged. For Flatpak or container builds use consistent mounts or regenerate
  with paths visible to clangd, including flags, headers and the build directory.
  Paths from another checkout or namespace are never guessed by suffix.
- Restart after changing startup settings. Reload the workspace after changing
  artifacts. Keep the cache outside the discovery locations.

## Queries and freshness

The operations are `workspaceSymbols`, `definition`, and `references`.
Symbol lookup accepts `query` and optional `exact: true`. File queries use an
absolute `file`, zero-based UTF-16 `line` and `character`. References can include
the declaration with `includeDeclaration: true`.

All queries accept a `limit` from 1 to 100 (default 30), an optional in-workspace
file or directory `scope`, and `format: "citations"` for one-based `file:line`
output. The default `positions` format returns exact zero-based positions.
Citations collapse multiple occurrences on the same line. `truncated` reports
result limiting. Backend coverage depends on what the selected project can index.

Python and C++ queries wait for initial indexing. A long-running index can
return `lsp_index_pending`. Retry explicitly. Backend failure returns a
structured error and a later explicit call can start a new worker.

clangd can resolve a header through a compile command for an including
translation unit. If a query returns `lsp_index_failed` for missing headers,
check both the header and an including source file with the configured clangd
executable using `--enable-config=false --compile-commands-dir=/path/to/database-directory
--check=/path/to/source-or-header --log=verbose`. The inferred command and
internal include paths show which toolchain clangd selected. If clangd selects
a GCC installation without C++ standard headers, put
`--gcc-install-dir=/path/to/lib/gcc/target/version` in the relevant commands
in the operator-supplied database used for navigation. Explicit system
include paths are also supported. Reload the workspace after updating the database.

Open documents are bounded to 16 files and 1 MiB per file, or the operator's
lower file limit. The adapter refreshes open texts from disk and retains no
result cache. For changes to unopened dependencies or project metadata, use
`workspace.open` with `reload: true`. PipeLang references are closure-scoped.
They cover checked locals, parameters, and supported source methods.
With a compiler and editor server that project nominal type occurrences, they
also cover direct nominal field and parameter annotations. The worker passes the
configured entry URI so references queried at an imported type declaration can
include matching occurrences in the entry's import closure.

## Local verification

After `core.build`, run `dockpipe --workflow integration.lsp` with the desired
backends provisioned. Set `FREEFLIGHT_PYRIGHT` to the Node module,
`FREEFLIGHT_CLANGD` to the clangd executable, and
`FREEFLIGHT_PIPELANG_SERVER` and `FREEFLIGHT_PIPELANG_COMPILER` to the
PipeLang executables from the configuration example. Missing test inputs
skip the corresponding evidence. For the real-source checks, optionally set
`FREEFLIGHT_CPP_TEST_DATABASE` to a compilation database for FreeFlight and
`FREEFLIGHT_GO_DOCKPIPE` to the DockPipe checkout. The Python real-source check
uses the existing FreeFlight packaging helper files.

Set `FREEFLIGHT_LSP_BUNDLE` to an assembled or extracted bundle root to run
the same tests through its FreeFlight executable, Node runtime and LSP adapter.
Native packaging runs the Node LSP handshake test on the assembled bundle and
again after MCPB extraction. The real backend tests use the explicit tool paths
above.

Set `FREEFLIGHT_PIPELANG_TYPE_NAVIGATION=1` with the type-aware PipeLang tool
pair to run the imported interface fixture. Set
`FREEFLIGHT_PIPELANG_PIPESERVE` to a PipeServe checkout to verify exact
definitions and references for `IHttpApplication` there.
