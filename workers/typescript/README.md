# Internal TypeScript / JavaScript engine

FreeFlight's C++ server starts this worker; users configure only FreeFlight. TypeScript 7.1.2 supplies native project loading and diagnostics. The pinned TypeScript 6.0.3 Language Service supplies editor operations during migration. Node 22 or later is required in development and must be provisioned in distribution. No plugins, npm hooks, project scripts, transpilation or emitted code are executed. `dockpipe --workflow workers.typescript` stages the worker and tests in `bin/.local/typescript`, installs the pinned lockfile with npm lifecycle scripts disabled, and runs the semantic suite there. Dependencies never need to be installed under source directories. The workflow uses CMake file-copy commands, `npm ci --ignore-scripts --prefix bin/.local/typescript`, and `node --test bin/.local/typescript/test/worker.test.mjs` as native operations. Launch the staged worker with `node bin/.local/typescript/worker.mjs`.

## TypeScript 7 migration

The worker starts the bundled platform compiler by absolute path through
`typescript/sync`. One session serves the open workspace. Configuration and
program reads go through the worker's bounded filesystem callbacks. External
code execution is disabled, writes and removals are rejected, and closing the
workspace releases the compiler. Each cached project can retain both a native
program and an editor service. The snapshot budget excludes both engines'
internal memory and the compiler process.

The editor uses the same discovered files, compiler settings and TypeScript 7
standard library. The `typescript-editor` npm alias pins 6.0.3 for navigation,
symbols, hover, signatures, hierarchy and previews. Quick fixes use the editor's
own diagnostics, so TypeScript 7 diagnostics can differ from the available fixes.
There is no fallback to 6 for a failed native diagnostic request.

Remove the alias and its packaging once the remaining editor operations can
run against a bounded TypeScript 7 filesystem. Verify exact ranges, identities,
write flags, edit hashes, no-write behavior, invalidation, resource failures and
shutdown on every supported platform before removing the compatibility path.
A standalone language server with unrestricted filesystem access would bypass
the worker's read limits.

## Worker protocol

The internal transport is one UTF-8 JSON request per line: `{ "id": 1, "method": "open", "params": { "root": "/authorized/workspace" } }`. Responses contain the same ID and either `result` or `error.message`. C++ must authorize the root before opening it. `capabilities` reports implemented methods. Queries take `file` (absolute or relative to root) and zero-based UTF-16 `line` / `character` where needed. Rename also requires `newName`; it returns previews and SHA-256 preconditions only and never writes files. `organizeImports` takes a file and returns the same preview edit structure, using the official TypeScript import organization API. Symbols are per document. A definition inside the packaged TypeScript standard library may be returned; other reads remain confined to the authorized root, including symlink targets.

Nearest tsconfig.json or jsconfig.json is respected, including safe in-root inherited configuration. Configuration is re-read for each request; content hashes drive incremental source versions. Source changes become visible on the next request. Each worker retains at most eight language service projects. The core passes validated operator-owned `resources` on internal `open`; queries cannot override that policy. Defaults are 32 MiB per file, 512 MiB aggregate unique file bytes across retained projects, 50,000 files and 500,000 config-discovery directory entries. Maximum configurable values are respectively 256 MiB, 2 GiB, 200,000 and 2,000,000; values must be positive integers and the file budget cannot exceed the aggregate budget. Configurations and packaged TypeScript library files read by the service also count toward byte/file budgets. Project source sizes are accounted before semantic loading; imported files are admitted as read. Resource failures contain `code`, root-relative `path`, `resource`, `observed`, `limit` and `remediation`, and dispose retained projects so a corrected workspace can recover. No source is silently omitted because it exceeds a budget.

Reads enforce limits on actual bytes even if files grow. A snapshot LRU is bounded by the smaller of 64 MiB and the configured workspace budget, charging at least UTF-16 text size. Device/inode/size/mtime/ctime metadata invalidates snapshots; unrelated unchanged snapshots are reused for at most five seconds before content is reread. Every direct query target and every edit-preview precondition is freshly read. There is no filesystem watcher: unrelated metadata-preserving changes can therefore take up to five seconds to appear, and actively hostile filesystem races remain outside the security guarantee. Content-version metadata is retained separately from the text LRU, bounded by the configured file count and subject to the same metadata/five-second validation. TypeScript already retains analyzed snapshots, so evicting our text cache does not force rereading every unchanged dependency on large-project version checks. Cached text and content versions reduce repeated I/O and hashing; it does not bound TypeScript's complete AST/semantic heap to the snapshot budget. The C++ owner should bound worker RSS, supervise processes and terminate a worker for cancellation; synchronous TypeScript calls cannot consume a cancellation notification mid-request. No cancellation capability is advertised.

Limitations: no project-reference solution builder, no cross-workspace configuration or external symlinked dependency reads, no language service plugins, no cross-project symbol aggregation, type hierarchy or analyzer extensions. In inferred projects only the queried file and its imports are included; configured projects include their configured source set. Configured projects declaring TypeScript `references` fail explicitly with `unsupported_project_references`; this worker cannot claim complete solution-graph results. Imports across project directories within the authorized root are supported in the selected language-service project, but reverse references from separately configured projects are not aggregated. Snapshot reads use filesystem paths, not an OS sandbox; authorization assumes the owner controls workspace changes during requests. Packaging must include this directory's pinned dependency and Node runtime. The worker alone is not the user-facing MCP server.


## Verified operation contracts

| Operation | Input beyond `file` | Result |
| --- | --- | --- |
| `symbols` | none | Document declaration tree with ranges |
| `definition`, `references`, `implementations` | `line`, `character` | Semantic locations; references include write access |
| `hover`, `typeInfo` | `line`, `character` | Official QuickInfo declaration/type display and documentation (`typeInfo` is an explicit alias, not a type graph) |
| `diagnostics` | none | Compiler syntactic and semantic diagnostics |
| `signatureHelp` | `line`, `character` | Parameter displays and selected argument |
| `workspaceSymbols` | `query`, optional `limit` (1–500, default 100) | Search within the project selected by `file`, with `scope: selected-project`, items and truncation flag |
| `callHierarchy` | `line`, `character` | Prepared items, incoming callers, outgoing callees and call-site ranges |
| `rename` | `line`, `character`, `newName` | Rename preview with file hashes |
| `organizeImports` | none | Import edit preview with file hashes |
| `codeActions` | `line`, `character` | Diagnostic quick-fix previews at the selected position |

Code actions are independent alternatives, not a combined edit set. Commands (including package installation) and new-file fixes are excluded. Existing-file edits must be inside the root; same-position insertions are merged in service order, overlapping replacements are rejected, and content must match the analyzed snapshot. Call hierarchy rejects results exceeding 100 roots or 500 edges per direction rather than silently dropping results. Code actions are limited to 100 alternatives. No edit application API is exposed.

Verification on macOS ARM64 with Node 24.22.0 and TypeScript 6.0.3 uses the `workers.typescript` DockPipe workflow. Fixtures check declaration names, exact reference counts, concrete implementation locations, inferred types, incoming/outgoing call identities, edit text/ranges, content hashes, no-write behavior, incremental updates, UTF-16 offsets, malformed transport recovery, and configuration/path boundaries. This fixture suite does not establish full monorepo or cross-platform coverage.


Resource regression fixtures exercise a 9 MiB generated file with exact definition and changed-diagnostic checks, a 72 MiB configured source set with exact symbol results, threshold equality/overflow, actual mid-read growth, aggregate/directory errors, recovery, malformed policy and query override rejection. These synthetic sources deliberately use large comments and do not establish memory/performance for equally large syntax-heavy generated programs. Warm-request tests verify only the direct target is reread and rehashed, including the 72 MiB source set whose UTF-16 text exceeds the text-cache budget; a forced expiry verifies the periodic content fallback.
