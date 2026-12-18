# Internal Python, C++, and PipeLang engines

One FreeFlight instance can register these optional project engines alongside
Go, C#, JavaScript, and TypeScript. Each engine uses the existing C++ MCP
authorization, discovery, request limits, cancellation, and process custody.
A single Node worker translates requests for the selected backend through the
same bounded stdio transport used by Go. The backends own language semantics.

## Startup configuration

Use Node 22 or later. Configure each backend with absolute paths. Every project
root must be trusted through a startup `trustedRoots` entry, a descendant
of one, or a verified Git worktree of a trusted repository. The following is an `engines` map fragment for an operator-owned FreeFlight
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
    "discover",
    "/cache/freeflight/clangd",
    "--sdk",
    "/opt/pipelang"
  ],
  "pipelang": [
    "/runtime/bin/node",
    "/freeflight/workers/lsp/worker.mjs",
    "pipelang",
    "/runtime/pipelang/language-server.js",
    "/runtime/pipelang/bin/pipelang-modelc",
    "auto",
    "--sdk",
    "/opt/pipelang"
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
| C++ | clangd's index from build metadata or inferred translation units. Supply all generated headers, compile options, and system include paths needed by the selected toolchain. The worker copies in-root compile units into the configured writable cache. It disables clangd config discovery and compiler probing. [clangd compile commands](https://clangd.llvm.org/design/compile-commands) |
| PipeLang | Ordinary-model semantics for the listed `.pipe` source roots and the entry's import closure. Configure the owning compiler's headless editor server and a compatible installed `pipelang-modelc`. The worker discovers an entry and up to sixteen project source roots within the selected workspace. [PipeLang assessment](../../docs/go-navigation.md#what-pipelang-already-exposes) |

## Automatic project discovery

The core compiles `src/discovery/ProjectRules.pipe` with the pinned PipeLang
compiler during the CMake build. No project scripts run during discovery.
The existing LSP adapter forwards the server-selected compiler roots to the
editor and keeps direct navigation restricted to the project roots.

Use the same startup commands for all projects. No repository files or worktree
paths are required in the configuration. Keep the existing trust boundary and
call `workspace.open` with the checkout or project directory. Discovery runs on
engine open. Reopen with `reload: true` after changing the project layout.

The optional `--sdk` pair points at a provisioned PipeLang toolchain tree.
Omit both arguments for projects that do not need these dependencies. The
compiler can read `sdk/libraries` under that tree. Inferred C++ commands add
`sdk/pipeview/model/native/include` and `modules/json/include` there. Use
matching compiler and library versions. The SDK is an analysis dependency.
Its path does not become an authorized workspace or a navigation destination.

PipeLang defaults to automatic selection when given just the editor server and
compiler. It scans regular `.pipe` files, groups them beneath conventional
`src` directories or their containing directories, and removes overlapping
roots. A literal `--project-entry` in a sibling CMakeLists.txt can select an
existing file beneath `src`. FreeFlight never executes CMake. Otherwise it
prefers Entry.pipe, Main.pipe, then Startup.pipe and finally the first sorted
source. The compiler resolves imports. Analysis covers one entry closure.
For independent applications in a monorepo, open the application directory
to narrow the search. Existing explicit entry and source-root arguments still
select just those paths and must all be inside the workspace.

C++ first uses local or verified inherited build metadata. When no database
exists, `discover` indexes local translation units with C17 or C++20, adding the
checkout, include and src directories. Capabilities report `inferred-commands`
and `degradedFidelity`. Build-specific flags, generated files and external
dependencies can be missing. Invalid or ambiguous databases still produce
errors. With inferred flags on Linux the worker can match /usr/bin/c++ to a
versioned GCC installation using the driver symlink and header files, without
executing a compiler. Existing databases keep their own flags. The legacy
`auto` mode without `--sdk` continues to require a database.

## Selecting a compilation database for each C++ workspace

An absolute database path instead of `auto` pins one file for all roots. To discover local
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
- Enable `auto` only for trusted build metadata. The worker walks the selected
  project without following directory links, entering nested Git repositories,
  or searching parents. It excludes its cache. Discovery respects
  `maxDirectoryEntries`, eight databases, 32 MiB combined and `maxFiles`
  command records. Disjoint projects share one index. Overlapping source sets
  require an explicit build choice. External build directories require a pin.
- A verified linked checkout with no local database can reuse its main
  repository's association or discovered build in `auto` mode. The core supplies
  Git identity. Only existing canonical sources with counterparts inside the
  selected checkout qualify. Relative names alone never establish identity.
  The worker translates source and include operands. An existing host build
  directory can remain the working directory when that build is absent locally.
  Generate a checkout-specific database when branches require different flags,
  SDKs or generated files. FreeFlight cannot verify their freshness.
- For a container build, replace one ordinary association with five consecutive
  arguments in this order. Supply `--container`, the host project root, the
  host build directory, the container source root and the container build
  directory. Read the last two from mount metadata or CMake's
  `CMAKE_HOME_DIRECTORY` and `CMAKE_CACHEFILE_DIR`. Use absolute normalized
  directories. The more specific prefix wins. Keep SDKs and generated headers
  visible to host clangd. A path mapping grants no workspace access.
- Prefer `arguments` arrays. Translation supports simple quoted command lines.
  Escaped command strings and response files require an expanded argument array.
  Missing or incompatible inputs return `lsp_backend_unavailable`. Inspect
  `analysis.loadWarnings` for skipped commands in a partially usable database.
  For CMake, export commands with `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` and
  generate required headers separately. FreeFlight never runs the build.
- Restart after changing startup settings. Use `workspace.open` with
  `reload: true` after replacing a loaded database. Keep caches outside
  project trees and use the matching server and workers together.

## Queries and freshness

The operations are `workspaceSymbols`, `definition`, and `references`.
Symbol lookup accepts `query` and optional `exact: true`. File queries use an
absolute or workspace-relative `file`, zero-based UTF-16 `line` and `character`. References can include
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
