# Security

Report reproducible security problems privately to the repository maintainers
through GitHub's available security reporting interface; do not publish credentials
or sensitive source. No dedicated reporting address is invented here.

FreeFlight has no mandatory account, telemetry, upload or runtime network feature.
Startup configuration explicitly authorizes workspace roots and trusted absolute
worker executables. Default source loading never invokes MSBuild targets, TypeScript
plugins, repository scripts, Roslyn generators or repository analyzers. Third-party
dependencies are installed during explicit development/provisioning only.

Startup authorization covers registered linked Git worktrees, including those
outside the configured directories. Protect the owning repository's Git metadata
and trust all its branches before enabling project evaluation. The server checks
the registration and reciprocal paths on use. It does not monitor filesystem
changes between calls or defend against concurrent hostile filesystem races.
Runtime workspace selection cannot expand startup authorization. No-argument
startup grants no filesystem access; client roots are informational candidates,
not grants. Closing a runtime workspace releases its workers but does not erase
the immutable startup policy, so an explicit authorized reopen remains possible.
Removing a client-root suggestion closes only analysis workspaces explicitly
associated with that suggestion. See docs/workspaces.md for scope and revocation
semantics. No unrestricted local-access mode is enabled.

The process boundary provides cancellation and fault isolation, not an OS security
sandbox. Workers retain the server's OS privileges. Their environment is reduced
to runtime search, OS/temp/locale and .NET root settings, plus Windows APPDATA
required by NuGet project loading. Windows values are read and passed as Unicode
without a lossy ANSI-codepage conversion; this does not expand the allowlist. Unrelated credentials,
NODE_OPTIONS and DOTNET_STARTUP_HOOKS are not forwarded. Run with only the OS
permissions needed; filesystem access is not constrained by this environment filter.
MCP and worker paths use UTF-8 at the protocol boundary; Windows CLI paths enter
through the wide-character entry point. Filesystem authorization uses native paths.
Canonical path checks reject ordinary traversal/symlink escape but do not make
concurrently hostile filesystem mutation race-free. This limitation blocks claims
of secure multitenant hosting. Only local single-user stdio is implemented.

Rename/import edits are previews. Original hashes help callers detect stale edits;
FreeFlight never silently applies them. Arbitrary repository configuration must not
be promoted into executable commands.

In the development branch, a startup-only `trustedRoots` array is the normal
bundled configuration. Every entry grants both filesystem access and trusted
C# project loading for descendant repositories, including future projects.
No separate `roots` array is required. This source-folder interface is unreleased;
published preview `v0.1.0-preview.20261020.trusted.1997d38` requires both arrays.
Legacy configurations with explicit `roots` retain safe-source access unless a
contained directory is separately trusted; `--workspace` remains safe-source.
Tool calls cannot add trust. The internal worker also retains its advanced
`--trusted-msbuild` argument. It uses MSBuildWorkspace design-time evaluation, which can execute
repository targets and imports with the worker's OS privileges. Do not enable it
for untrusted repositories. Opening a normal workspace cannot enable this mode.
No restore or ordinary build is requested; that does not prevent design-time code
execution. Project/document root validation occurs after evaluation and cannot
undo side effects or sandbox imports. Analyzer and generator references are removed
before semantic compilation. Trusted mode requires a compatible installed .NET SDK;
default safe-source mode remains self-contained. See workers/roslyn/README.md for
the explicit configuration, tested project scope and remaining fidelity limitations.

Trusted project warning recovery is narrow: NU1510/NU1603/NU1701/NU1903 require exact,
project-bound Warning evidence from restore assets; warnings, including vulnerability
advisories, remain visible with degraded fidelity. Unknown load failures remain
fatal. Restore assets are untrusted data and are size/depth bounded; reading them
does not grant execution authority. See docs/workspaces.md for policy and reload.

Trusted design-time logging uses Roslyn's supported MSBuild BinaryLogger with
project imports omitted, in an temporary directory (0700 on Unix; inherited temporary-directory ACLs on Windows). Replay limits are
checked after evaluation; this is not a hard disk/RSS quota on repository code.
Normal/error completion deletes temporary logs; forced termination or a crash can
leave evaluated project metadata. Logs are never uploaded. Error events remain
fatal even when their text matches a recorded NuGet warning.

Trusted MSBuild graphs may declare source inputs outside the selected workspace
(for example Microsoft.NET.Test.Sdk's generated Program source in the NuGet cache).
Only exact source paths returned by that explicitly trusted evaluation enter a
session-local compiler-input catalogue. This is not a directory grant: direct MCP
file queries, workspace selection and editable paths retain the workspace boundary.
External declarations and references participate in semantic analysis; a rename
that would touch any external input fails without returning a partial edit preview.
Shared external files retain each project's separate compilation context.

All external inputs retain file/aggregate resource limits and strict UTF-8 reads.
Symlink/reparse components are rejected at registration and refresh. Unix opens
are nonblocking/no-follow; nonseekable sources such as FIFOs are rejected before
reading, and seekable inputs remain byte-bounded. This is not a race-free filesystem
sandbox: concurrent hostile directory replacement and trusted MSBuild execution
retain the limitations described above. The catalogue does not independently prove
that a package is benign: the operator has already authorized the project's design-
time evaluation and its declared compiler inputs. No analyzers/generators are enabled.

The optional Go worker requires an explicit startup `trustedRoots` entry for
the selected project in addition to its configured absolute worker, gopls and Go
toolchain paths. It starts gopls in stdio mode with a restricted environment, a
separate cache and telemetry disabled. The Go environment disables automatic
toolchain switching, module fetching, VCS, cgo and external package drivers.
gopls and Go can read build metadata, the toolchain, the operator-provisioned
module cache and local module paths selected by project metadata. This is
trusted project analysis within the existing worker process boundary. A
`go.work` or local module replacement can refer outside the selected root.
FreeFlight canonicalizes returned paths and omits external locations. Client
requests cannot change trust, toolchain paths, the module cache, or gopls options.

The optional Python, C++, and PipeLang workers use the same startup project
trust. Python uses a configured Pyright module with interpreter discovery
disabled. C++ consumes a startup-pinned compilation database or, with explicit
`auto` opt-in, build metadata discovered inside the trusted workspace. Only
startup configuration can associate an external build directory with a root.
These settings grant no additional workspace access. FreeFlight does not
execute compiler commands. When metadata is absent, discovery mode can infer
commands for sources in the checkout. clangd config discovery and query-driver
probing are disabled. PipeLang uses configured absolute tool paths and explicit
or discovered project sources inside the selected workspace. The native editor compiler embeds pinned SDK libraries. Optional C++ startup
`--sdk` paths allow analysis of installed PipeLang headers as
dependencies. Project files and MCP requests cannot supply SDK locations or
grant access to them as workspaces. These are normal local-process
boundaries. The servers can read dependencies and build metadata under the
operator's permissions. Returned paths are canonicalized to the selected root.
