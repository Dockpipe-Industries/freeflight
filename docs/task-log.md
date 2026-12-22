# Execution log

## 2026-12-18 — Restore site image builds

Both site environments failed during apk package selection. The pinned image
contained BusyBox r31 and the signed Alpine 3.24 index offered r35. Updated
all three coupled r32 pins together. The base digest and other pins are unchanged.
See [the layer check](acceptance.md#site-container-dependencies-2026-12-18).

## 2026-10-19

- Created isolated workspace; active DockPipe, Nucleon and Biztraak worktrees untouched.
- Verified organization via GitHub repository metadata. Created public freeflight,
  Apache-2.0 initial commit, four required branches and master default.
- Inspected actual Cloud workflow organization, repo.check and pinned CI toolchain.
- Found installed DockPipe 0.6.14; provisioned isolated official native toolchains.
- Current DockPipe manifest has no typed general MCP gateway contract. `kind: mcp`
  alone is insufficient proof of installation/federation. Integration remains pending.
- No protection changes, credentials generated, production release or deployment.

### Instruction prerequisite and requested tool upgrade

Implementation/builds paused immediately when the prerequisite arrived; existing
code preserved. Inspected actual Cloud router/task schemas and current extracted
DorkPipe 0.6.5 package at c284f043 (older embedded package was 0.6.2). example.brain
only seeds four brain docs and still declares windows/deb with Docker/providers;
software.dev selects task packs rather than generating the full router.
Reused schema-1 routes, schema-2 open task index, four baseline brain roles and
scoped AGENTS instructions, covering all current amendments. No duplicate package.

Homebrew refresh and specifically authorized DockPipe-only upgrade completed to
0.6.20-staging.39285769512.1.0399bb37bb7d. Both CLI locations report 0.6.20.
`dockpipe workflow validate workflows/repo.check/config.yml` passed. Actual
`dockpipe --workflow repo.check` passed: required files/tracked hygiene, eight
routes and five open tasks. PyYAML 6.0.2 used from isolated validation environment.
Gate verified; see docs/toolchain-verification.md for pins and remaining CI distinction.

Pre-gate evidence: core/process CTest 2/2; TS baseline 10/10; Roslyn semantic,
malformed-input and cancellation checks; mixed C++ MCP-to-real-worker integration
passed. New TS extension edits subsequently had 13/15 tests and remain unqualified.
Native bundle stopped at NU1004 (osx-arm64 missing from locked NuGet graph).

### Subsequent qualification and branch correction

Resolved locked RID graphs; TS worker suite 17/17, Roslyn safe-source suite,
real-worker MCP integration and official MCP SDK client compatibility passed on
macOS ARM64. Native and MCPB bundles passed extracted semantic checks and archive
file/hash verification. These are local evidence, not a production release.

Published implementation d00f257f7df250839478b687b79a2db9ca47b250 to dev via the
existing authorized GitHub app after the local PAT rejected workflow-file pushes
for missing workflow scope. No credentials or access permissions were expanded.
Draft PR #1 is dev -> staging. Hosted CI revealed Xcode15 libc++ limitations,
Windows test header order, and a Linux JSON temporary lifetime defect. Fixes are
being qualified; local core/process CTest passed 2/2 after the lifetime fix.

Jamie's immediate correction moves ALL implementation to js/dev. Switched local
branch preserving edits and fast-forwarded remote js/dev to the existing dev
commit without rewriting either branch. Future changes use js/dev -> dev ->
staging -> master promotion PRs. The prior dev commit remains accurately recorded.
Read-only GitHub inspection found master/dev/staging protected=false, protection
endpoints returned 'Branch not protected', and inherited/repository rulesets list
was empty. No protection settings changed; proposed protections await action-time
approval.

### Approved branch protection applied

Jamie explicitly approved protection of dev/staging/master with no mandatory
reviewer approval. Read actual check runs before setting requirements: four
`Qualify (...)` platform checks and `cpp` from GitHub Actions app 15368, plus
`CodeQL` from app 57789. Applied and read back each branch: required pull requests,
strict/up-to-date checks, resolved conversations, enforce_admins=true,
required_approving_review_count=0, allow_force_pushes=false, allow_deletions=false.
js/dev and other repositories were not modified. Settings succeeded; no credential
expansion was necessary.

### Native, real-project and release-tool hardening

Windows qualification exposed UTF-8 fixture encoding and native-path comparison
assumptions; corrected tests without relaxing semantic assertions. Subsequent
qualification is tracked per exact commit; no old pass qualifies new edits.

Actual FreeFlight.Roslyn.csproj qualification now passes through the C++ MCP
endpoint on macOS ARM64: exact definition, all six references, the expected hidden
CS8019 import diagnostic, injected CS0029 and incremental removal, original source
hashes unchanged. It uses an explicitly trusted disposable project copy. This is
one actual project, not evidence for large solutions. It exposed a macOS spawn
bug that closed stderr; explicit stderr inheritance now preserves startup warnings
while unrelated descriptors remain isolated. Core/process CTest passed 2/2.

Initial SDK output reported HTTPS development-certificate initialization. Read-only
checks found no matching localhost certificate in the default login keychain or
.NET certificate-store files, so creation remains unconfirmed. No trust/cleanup
action occurred. Test restores and worker environments now explicitly disable
certificate generation and first-time behavior.

Expanded auditing found unpatched high-severity dependencies in the official MCPB
CLI build-time graph. Removed that CLI dependency instead of weakening the audit.
Packaging uses the documented standard ZIP format, pinned official MCPB 0.3 schema
and upstream MIT notices. Five schema/archive tests, eight installed protocol tests,
native and extracted semantic checks passed. Dependency audit passed with zero
TypeScript/client findings and no NuGet findings. Local dirty-source receipts are
correctly ineligible for release promotion.

Added release.prepare and registry.publish policy validation. Registry publication
requires verified real asset URLs, exact tag/source identity, and existing explicit
authentication. No tag, production release or Registry listing has been published.

A transient Mac transport disconnect interrupted a read-only Git-status call.
Fresh pwd, Git status/log and process-list reads confirmed shell continuity; the
interrupted call did not mutate files or push commits. Existing receipts preserved.

The Qt Quick/WebAssembly site passes actual Chromium desktop/mobile rendering
and navigation with no console errors, for staging and production SEO modes.
Pinned Qt source archives, original notices and relink source are retained.
Container build/smoke is authored for hosted CI; no Docker daemon or infrastructure
was started locally. Both proposed FreeFlight DNS names remain undeployed.

Added DockPipe dev/clean/development.test with explicit configuration, selective
preview-first cleanup and three policy tests. Existing generated site/package
receipts were not removed. Developer onboarding records native alternatives.

Hosted run 39326150685 at 33075a92f3d71ea66288046fe7e3d257661256f3 passed Linux
x64/ARM64 and macOS ARM64 including native bundles. Windows passed core, both
workers and integration but failed the SDK-client directory assertion because
Windows expanded an 8.3 path alias. A native realpath comparison preserves exact
directory identity; the next run must prove the fix.

A focused robustness check found JSON parsing had only byte bounds. Added early
128-container nesting rejection for requests, configuration and worker replies.
Tests reject 10,000-level input, accept the documented boundary, recover on the
next valid request, and stop a worker returning invalid nested data. DockPipe
core build, CTest 2/2 and formatting pass; hosted requalification remains required.

Qt dependency review found high-severity advisories affecting the original 6.8.3
pin. Earlier renderer checks remain historical functional evidence, not a clean
security qualification. Updating the website toolchain before production release;
no vulnerable site build has been deployed.

Qt 6.12.0/Emscripten 5.0.5 now build locally and pass actual staging/production
Chromium desktop/mobile navigation and SEO tests. Source and notice receipts were
regenerated. Container base scanning found zero HIGH/CRITICAL findings across
70 OS packages; exact built-image scanning remains a hosted gate. Release policy
tests pass (34), with provenance and audit binding. No deployment occurred.

Owner requested a pause on new hosted CI/release uploads while GitHub budget and
usage concerns are diagnosed read-only. Local implementation and evidence are
preserved; no artifact/cache deletion or spending-control change was made.

Read-only inspection found no quota error in the inspected failing runs; failures
were implementation/test issues and artifact uploads succeeded. Owner authorized
resuming bounded CI with existing zero-dollar overage budgets unchanged. To avoid
duplicating large candidate archives, PRs still build and qualify everything but
retain only diagnostic evidence; canonical push runs retain release artifacts.
No existing artifacts were deleted.

Candidate d30f780e9073e5f132cf9399038fec24886d2f3b PR CI 39329692409 passed
Linux x64, Linux ARM64 and macOS ARM64 complete native qualification. Both Qt
site modes passed actual browser navigation, serving-container smoke and exact
image vulnerability checks. CodeQL run 39329692386 passed. Windows passed core,
workers and mixed-engine integration but failed the actual Roslyn project load:
NuGet assets processing reported null path1. This is an unresolved Windows
runtime issue, not a passed release gate. No promotion or publication occurred.

Source-notice review added nine pinned Emscripten runtime license/AUTHORS files
to served notices and a hashed archive. Local site.sources and site.build passed;
next-candidate hosted requalification remains required. Closed completed routing
task and refreshed stale release/site task descriptions to reflect evidence.

Windows project-load fix preserves only APPDATA, which NuGet's lockfile reader
requires for its user-settings directory. Regression tests preserve that path
while rejecting NuGet credential and .NET startup-hook environment variables.
Local DockPipe core build, CTest 2/2, lint and actual-project integration passed;
Windows still requires hosted verification. Release-policy tests now pass 35
cases, including required pinned Emscripten notice archive/receipt integrity.

Candidate a9e37ca99a021853cf2e50eaea1d5f3578498812 PR CI 39330975608 passed
Linux x64/ARM64, macOS ARM64 and both Qt site modes. Windows passed actual
project semantics and official-client compatibility, confirming the NuGet path
fix, then failed Python's attempt to launch the npm command shim. Moved that
audit invocation into a native DockPipe step; all six local dependency-audit
steps now pass, with zero npm findings and no NuGet findings.

Focused Windows review found ANSI/UTF-8 conversions could corrupt non-ASCII
workspace and environment paths. Windows now reads the allowlisted environment
through its wide API; wide CLI arguments normalize to UTF-8, and filesystem/JSON
boundaries explicitly convert UTF-8. Unicode protocol fixtures and exact-path
assertions pass locally with core CTest 2/2, lint and repo.check. Windows-specific
execution remains a hosted gate. CMake selects the static MSVC CRT for the C++
core/tests so ordinary standalone users do not need a separate VC++ runtime for
that executable; Node/.NET runtime closure is a separate qualification concern.

After a reported 21:59 UTC transient environment disconnect, fresh pwd, Git status
and process inspection verified shell continuity and preserved edits. No external
action was uncertain and no push or deployment was repeated.

Separate DockPipe PR #168 at 98867e03 passed CI 39329758384 (Linux, Windows and
Cockpit) and CodeQL 39329758498. Flatpak qualification was still in progress when
checked. This verifies the scoped discovery/configuration changes, not an
implemented MCPB installer or gateway lifecycle.

Full local package.native qualification passed after the Unicode changes:
10 installed protocol tests, Roslyn safe/trusted suites, bundled TS/JS/C# semantic
assertions, and fresh MCPB extraction from Unicode/space paths. Five PE policy
tests and five MCPB tests pass. The Windows core import gate rejects dynamic
VC++ runtime dependencies and records actual import names; real Windows execution
remains pending. Evidence: bin/.local/package-native-unicode-pe.log. Generated
local artifacts contain dirty-source provenance and are not release candidates.

Candidate 122237f46bef1b9e177caef4bcadddc70ea1de68 Windows run
39332231466 passed Unicode workspace discovery and process tests, but a Python
echo fixture decoded raw UTF-8 using the Windows legacy code page. Corrected
the fixture to read bytes and retain exact Unicode assertions. MCP test clients
now explicitly use UTF-8 and send raw non-ASCII JSON. Roslyn independently uses
strict UTF-8 standard-pipe readers/writers with no BOM; new tests verify Greek
and Japanese filenames/symbols, exact UTF-16 definition positions after an emoji,
and controlled rejection of invalid/truncated UTF-8.

DockPipe worker build/safe/trusted suites, actual-project integration and core
tests passed locally. Complete package.native qualification passed again with
the updated bundled worker, Unicode installation paths and fresh MCPB extraction;
evidence is bin/.local/package-native-strict-utf8.log. Windows remains pending
next-candidate qualification. Distribution docs now state the actual runner
baselines rather than implying older-OS or musl compatibility.

Website and README installation copy now points to GitHub Releases and
candidate-specific qualification evidence instead of stale local-macOS-only
claims. Capability/security limits remain explicit. Content/link checks passed;
next-candidate hosted Qt builds and browser tests will qualify the changed copy.

Candidate 9da055b47931e9f9d7e4fb15e60f21ada5e7eeb8 Windows run
39333345879 passed core, raw UTF-8 workers, actual Roslyn project and official
MCP client checks, then failed the pinned MCPB schema checksum after Git
converted LF to CRLF. Added repository attributes for LF source text and exact
vendored schema bytes, without changing the hash or weakening verification.
An isolated Git autocrlf=true checkout regression reproduces the original
failure and verifies the policy preserves the exact upstream bytes.

Full local DockPipe package.native qualification passed: six MCPB tests, five
PE policy tests, installed protocol and worker/semantic checks, and fresh bundle
extraction. Evidence: bin/.local/package-native-attributes.log. repo.check now
requires the attributes file. Windows hosted qualification remains pending.

Candidate 27985882677e61c14269df413ef18f5579b9a0d0 passed all four native
platforms and both Qt site browser/container/audit jobs in push run 39334371543
and PR run 39334378171. CodeQL analysis workflows completed, but the separate
CodeQL alert check failed on tests/process.cpp:106 (alert #4, user-supplied crash
marker path). PR #2 was marked ready; its merge was rejected with HTTP 405 and
remains unmerged. No protection bypass or alert dismissal was attempted. Fixing
the test helper and rerunning qualification is required before promotion.

Protection readback for master/staging/dev confirms strict/up-to-date checks for
four native jobs, both Qt jobs, cpp and CodeQL; administrator enforcement and
conversation resolution enabled; zero required approving reviews; force pushes
and deletions disabled. DockPipe PR #168 also passed its Flatpak job, completing
its currently observed CI set. Registry publisher authentication is absent locally;
site deployment still needs the existing operator host/profile/transfer contract.

The crash helper now accepts only a fully parsed unsigned integer token. The
parent atomically reserves a unique private temporary directory; the worker
derives a fixed marker name and rejects symlinks. Seven invalid/missing/path-like
token cases preserve a sentinel, while the exact one-invocation and explicit
recovery assertions remain. Local DockPipe core.build, core.test (2/2), lint and
repo.check passed. The alert is not dismissed; hosted reanalysis must clear it.
Acceptance milestones now distinguish implemented/tested work from publication,
gateway lifecycle and broad language/project fidelity still pending.

Candidate 2c29369a3a5132d14204d7153f05985b5bea7a64 passed push CI
39335341348, CodeQL 39335341377, and the separate CodeQL alert check. Alert #4
was marked fixed without dismissal, then its bot thread was resolved. Promotion
PRs #2, #1 and #3 merged normally; master 70af9b1780ae516b71a94e967da077f5ba54a18b
has identical tree 56d04adba67d3d7cd73d0910e3d213b6bf6edd9f.

Verification-only release run 39337332446 stopped before publication because the
artifact API rejected Accept: application/octet-stream (HTTP 415). A read-only
reproduction confirmed that header fails while application/vnd.github+json returns
the expected HTTPS artifact redirect. No tag or release was created. The API
adapter needs a focused correction and another protected qualification/promotion.

A pinned macOS trial was downloaded from CI 39335341348, with GitHub ZIP digest,
inner archive digest and every installed file checksum verified. Source provenance
is clean 2c29369. Bundled Node 24.22.0 ran official MCP SDK 1.32.1 against the
packaged FreeFlight 0.1.0 and a disposable fixture: exact TS2322, definition range,
two references, JavaScript increment symbol, Roslyn CS0029/Widget symbol and clean
shutdown passed. Trial/configuration/receipt files are isolated under
bin/.local/trial-2c29369; no client configuration or existing workspace was modified.

The API collector now uses GitHub JSON Accept for all API calls; binary mode only
controls response consumption. Six offline regressions cover request headers,
binary/JSON handling, POST encoding and credential-stripping/host-restricted
redirects. DockPipe release.policy passes 41 tests; workflow validation, repo.check
and diff checks pass. No permission, pin, provenance or promotion rule changed.


The Linux-download priority adds official MCP SDK semantic qualification to
package.native for both assembled and freshly extracted bundles, using their own
Node and internal workers. Local package.native passed. Hosted Linux qualification
and public preview upload remain pending; no download is advertised yet.

GitHub API 2026-03-10 also removed merge_commit_sha from all PR payloads. The
collector now normalizes authoritative merged timeline commit IDs with exact
repository/timestamp validation and bounded pagination. DockPipe release.policy
passes 46 tests. A read-only rehearsal verified all 11 source artifacts, 8 native
archives, 7 supplementary artifacts and promotion chain #2 -> #1 -> #3. No tag,
release, permissions or promotion gates changed.


Linux x64 preview v0.1.0-preview.20261019.1ecf18d was published from clean source
1ecf18d. Push CI 39338684956 and PR CI 39338692303 passed all native/site targets;
CodeQL passed. All three published assets were anonymously downloaded and hashes
verified. Native archive SHA256 is
b144080a4488925ccb562fccf4712c4672b01302212dd7429865f5d913b92f2f.

Follow-up ELF inspection proves this Ubuntu24.04-built core needs GLIBC_2.38 and
GLIBCXX_3.4.32, incompatible with stock Ubuntu22.04's glibc2.35. A separately
qualified22.04 candidate is pending. The local Docker daemon is unavailable and
was not started; runtime execution must use isolated hostedCI. Branch-protection
readback confirms strict checks, admin enforcement, resolved conversations, no
force/deletion on master/staging/dev; zero approving reviews required. js/dev has
no branch protection.

Automatic approval review denied marking PR12 ready, treating draft-to-ready as
an external workflow commitment needing explicit approval. No bypass or retry
performed. Production promotion remains paused pending that approval.


Ubuntu22.04 candidate b22a53a passed job118359090816 in pushCI39340039835,
including exact bundled semantic tests inside a pinned clean Ubuntu22.04 container
with no network/host runtimes and unprivileged user65532. All18 ELF requirements
passed (core GLIBC2.34/GLIBCXX3.4.30). Published separate preview
v0.1.0-preview.20261019.jammy.b22a53a; all4assets anonymously downloaded and
SHA256 verified. Archive7253390795ee026cec2581f6a7184a4d0912fb0e65fcd3adec982462d1826668.
Prior incompatible preview notes link this replacement baseline. PopOS/Fedora/
Bazzite runtime testing remains pending; no host-image or client settings changed.
Current-client-root ergonomics assessment found MCP2026 roots deprecated and
informational; no authorization expansion or workspaceAPI change implemented.


Fedora44 clean-runtime qualification was added to the existing DockPipe Jammy
packaging gate, using the same native archive and a separately pinned official
Fedora image. It reuses bundled officialSDK tests under unprivileged/network-none
execution, records RPMversions and binds evidence to the exact archive/source.
Bazzite remains explicitly untested. Local release.policy passes52tests and
repo.check passes; actual Fedora runtime execution awaits hostedCI.

Follow-up verification: source009a9c1 passed pushCI39341090754 and PRCI39341094941
on all five native targets and both site configurations; both CodeQL runs passed.
Downloaded artifact12228657320 matches its GitHub outer digest. Its tar archive
005cd976a380d0c60a0d92cf3ea91d1f84607efaf7d4b438457f1d4f0d733fa8 passed exact
source/tree, native/MCPB payload, license, ABI and clean Ubuntu22/Fedora44 semantic
receipt checks. This candidate was not published; public b22a53a remains unchanged.

Workspace lifecycle follow-up is in progress: dormant no-argument startup, explicit
open/list/close inside immutable startup permissions, optional informational client
roots and candidate-associated session revocation. No unrestricted access policy
is introduced. MCP2026 roots are deprecated, so this is isolated compatibility
support; ordinary project tools do not depend on it. Cross-platform qualification
is required before publishing this new UX. Fresh branch-protection readback
confirmed strict/admin-enforced checks on master/staging/dev, eight required
contexts, zero required reviews, no force/deletion, and no inherited rulesets;
js/dev remains unprotected. No protection changes were made.

Local workspace lifecycle qualification passed: DockPipe format/core.build/lint,
16 protocol tests plus process tests, official MCP SDK clients with/without roots,
real TS/Roslyn integration and the explicitly trusted own-project C# test. The
native macOS ARM64 tar/MCPB package also passed extracted semantic and workspace
lifecycle checks (local dirty-source test artifacts, not publication candidates).
Legacy roots-change notifications invalidate associations before refresh; stale,
malformed and unresponsive replies are tested. Canonical path alias handling was
preserved. Exact-head hosted qualification remains required for these changes.

Independent review caught queued cancelled lifecycle calls still mutating state
and MRTR roots discovery bypassing duplicate in-flight ID validation. Dispatch now
skips cancelled jobs before state changes and validates IDs before early results.
A controlled-worker regression proves cancelled open/close/root updates preserve
state and release request IDs. Windows CI at78a6f46 also exposed locale decoding
in the synthetic Python worker; its IPC is now explicitly UTF-8 and the exact
Unicode assertion is unchanged. Local 17 protocol tests, process tests, lint and
official MCP SDK compatibility pass; the correction still requires hosted CI.

## 2026-10-19 — Dependabot integration-branch correction

The user requested all FreeFlight Dependabot ecosystems target `dev`. Updated
GitHub Actions, npm and NuGet configuration on `js/dev`; promotion remains through
the existing reviewed branch sequence. No dependency versions were changed and
no dependency PR was merged. Existing PRs #4–#11 are under individual review for
base-change contamination, compatibility and exact-head CI before disposition.
The separately qualified workspace UX remains commit `a617399`; this configuration
change must not be confused with an already published artifact.

## 2026-10-20 — Dependabot review and retargeting evidence

PRs #4, #5, #6, #7, #9, #10 and #11 were verified to contain only one dependency
commit relative to dev and retargeted to dev without changing their heads.
#6 is a draft: isolated DockPipe TypeScript qualification passed 2/17 tests and
failed 15 because TypeScript 7 no longer exports the classic Language Service API.
#10 is a draft: locked restore passed, but Locator 1.11.2's MSBL001 check rejects
the copied Microsoft.NET.StringTools runtime assembly. #11 is a draft: locked
restore fails NU1608 because Roslyn Workspaces.MSBuild 4.14 requires Common 4.14
while CSharp.Workspaces 5.9 requires Common 5.9. No checks were suppressed.

#8 could not be safely retargeted: its ancestry adds six unrelated development
commits and an 18-file diff. Draft replacement #13 preserves only upload-artifact
7.0.2's pinned action changes in the two existing dev workflows; #8 is closed
unmerged and its original branch remains intact. #13's promotion gate fails as
expected because the existing policy allows only js/dev into dev; compilation
is skipped by that gate. The other bot PRs' previous CI runs were cancelled,
except #8, whose green old-base run does not qualify #13. No dependency PR is
merge-ready. CodeQL init/analyze versions also require coordinated review for #7.

The target configuration is committed on js/dev and takes effect for future
Dependabot updates only after promotion to the default branch. No protected branch
was directly updated, no promotion exception or protection setting was changed,
and no dependency upgrade was merged. Reconciling dependency PRs into dev with
the js/dev-only promotion policy remains an explicit pending decision.

Separately, workspace UX commit a617399 passed push and PR CI/CodeQL. Its exact
Ubuntu 22.04 artifact, freeflight-linux-x64-35f6ef0b42563319.tar.gz, has SHA-256
b4e491d48a7b2b4dcc24b5ddd8256adc71668a5c31a0f445061df891a46e4028.
Independent archive inspection and clean Ubuntu 22.04/Fedora 44 runtime receipts
verify workspace switching, dormant startup and client-root revocation. It remains
unpublished; the public b22a53a compatibility preview and its notes are unchanged.

## 2026-10-20 — Narrow Dependabot promotion validator

Explicit follow-up authorization permits genuine Dependabot dependency-only PRs
into dev while retaining the normal promotion chain. Added DockPipe promotion.check
and positive/negative cases covering authentic identity, spoofed actor/author,
foreign head/base, invalid branch, unrelated ancestry/files, action commands and
permissions, package scripts/sources and dependency relocation. Independent review
found action/PackageReference swapping between unchanged steps/conditions; full
normalized-source positional comparison and regressions now reject both. Local
DockPipe development.test passes 11 promotion tests plus three lifecycle tests.
Repository protection settings and release qualification remain unchanged.

Reviewed action updates against primary upstream release documentation: checkout
7.0.1, setup-node 7.1.0, setup-dotnet 6.0.0, upload-artifact 7.0.2 and coordinated
CodeQL init/analyze 4.39.0 retain the existing inputs and SHA pinning. Explicitly
disable setup-node's automatic package-manager cache; retain upload-artifact's
default ZIP archive behavior required by release evidence verification. Dependabot
groups only the coupled CodeQL actions and Roslyn packages to avoid split upgrades.
Full hosted qualification is pending; no dependency PR is merged.

The supported Roslyn repairs are applied together on js/dev: both Workspaces
packages 5.9.0, Locator 1.11.2, and StringTools excluded from runtime alongside
MSBuild assemblies. Combined safe/trusted worker tests and self-contained macOS
ARM64 tests pass locally. TypeScript 7 remains incompatible and held.

## 2026-10-20 — Hosted dependency and legacy qualification

Implementation a6456c2 passed all five native push-CI jobs and both website jobs
in run 39346076164; both CodeQL runs passed. Windows qualification exercised
non-SDK C# projects targeting 4.7, 4.8 and 4.8.1 through actual C++ MCP, selected
SDK 10.0.402 / runtime 10.0.13 / MSBuild 18.9.15.50611, and emitted targeting-pack
hashes plus exact semantic assertions. Downloaded artifact 12230623607's ZIP
SHA-256 af7ce89f80ccce7c7981f01ff8590e3be841b6786cd019522665884b72b4d20b
was verified independently. Intermediate framework versions and additional legacy
project types remain unqualified. Updated earlier dependency-version prose to match
the repaired manifests. No dependency PR was merged.

The new upload-artifact action retained the required ZIP semantics. Independently
verified Linux tar freeflight-linux-x64-64b8711f25d8ceae.tar.gz has SHA-256
43030e2d097924f35e018489d7ebf707fd22575735edd33ccdc97ffd15db067a and matches
the native/MCPB source receipts and clean Ubuntu/Fedora tests. It is not published.
DockPipe Flatpak run 39342951155 completed successfully at 15eafc8.

## 2026-10-20 — Real Dependabot branch-prefix regression

Post-publication comparison with actual PR #6 exposed that npm's Dependabot branch
prefix is npm_and_yarn, while the package ecosystem key is npm. Added an explicit
branch-to-ecosystem mapping and tests using the real npm/nuget branch shapes; fake
npm-prefixed branches remain rejected. This workflow-only correction does not
change the published ba0c4ce runtime. It follows the ordinary protected promotion
chain with fresh checks; no permission or branch-protection exception was added.
# 2026-10-20 — Resource limits and incremental source reuse

- Diagnosed the published preview's hard-coded 2 MiB per-C#-file and 64 MiB
  aggregate cap; a user-supplied test summary confirms whole-repository loading
  was blocked while narrower-folder semantic queries worked. No private source
  was needed or copied into fixtures.
- Added one validated operator-owned resource policy forwarded by the C++ core,
  shared by safe/trusted C# and TS/JS. Runtime queries cannot raise it. Bundles
  retain automatic internal-worker discovery when configuration omits engines.
- Resource failures retain path, observed count/size, limit and remediation as
  structured MCP errors. Native package verification exercises this configuration.
- C# retains stable Roslyn documents with watcher/metadata invalidation and a
  five-second full-content fallback. Direct targets and rename sources remain
  freshly checked. TS retains bounded source snapshots and content versions.
- Local C# fixture: 71,725,175 source bytes, 25,587,657-byte largest file,
  55,000 generated constants; exact semantic checks pass. Warm query reads 56
  bytes and reuses three large files. Single open sample 0.124 seconds; this is
  not a latency distribution or production memory budget. Trusted 3 MiB fixture,
  cancellation, boundaries, recovery and watcher-bookkeeping overflow pass.
- Local core protocol/process and real-worker MCP resource/recovery tests pass.
  Real-project and official MCP client checks pass. TS/JS fixtures cover 9 MiB
  sources and a 72 MiB configured project; independent version metadata avoids
  text-LRU eviction causing repeated dependency reads/hashes. Unreadable configured
  sources and unsupported project-reference graphs now fail explicitly.
  Hosted CI and legacy Windows qualification pending at this entry. No release,
  merge, branch-protection change or unrelated DockPipe change was performed.

## 2026-10-20 — Paired scaling benchmark

Candidate runtime 986b60b passed all five hosted native targets, both site builds and CodeQL (CI 39357377175). Ran the existing DockPipe benchmark in comparative mode against a verified same-source macOS rebuild of published ba0c4ce. All 12 compatible baseline/candidate runs and all six candidate stress runs passed exact semantics and edit-refresh checks; old C# limits and TS/JS source omission were retained as failures. Results and memory tradeoffs are documented in docs/benchmarks.md. Benchmark tooling/documentation changes do not change the measured runtime. PR20 remains draft; no release or protected merge performed.

## 2026-10-20 — Pre-promotion correctness review

Focused review found and fixed retained TypeScript resolution after dependency creation/package metadata changes (also reproducible in the preview), plus an initial trusted Roslyn filesystem loader that could bypass the guarded snapshot read. Roslyn safe/trusted suites and all 34 TS tests passed locally. New assertions cover source add/remove/rename, inherited settings, package metadata, preserved timestamps, retained services and zero-byte C# workspace-symbol queries. docs/scaling-readiness.md distinguishes tested behavior, bounded freshness, limits and un-injected watcher failures. Historical timing observations are unchanged; correctness follow-up timings were not compared. Jamie authorized gated promotion and a fresh Linux preview after exact-head qualification; publication remains pending.


## 2026-10-20 — Local trusted-loading repair after 57851e3

This round is local and uncommitted. No push, publication, active client change,
private project edit, Linux access or user-session restart was performed.

- Reproduced Roslyn 5.9 warning-to-Failure behavior with controlled fixtures.
  Exact project/message-bound NU1603/NU1701/NU1903 warning evidence now permits
  useful graphs while preserving warnings. Supported binary-log replay rejects
  actual errors, same-message error collisions and warnings promoted to errors.
  Missing standard restore assets remain fatal; ambiguous custom layouts fail
  conservatively. No automatic restore or repository execution in safe mode.
- Added operator-owned `trustedRoots`, nested project discovery/selection,
  structured load errors, truthful loaded capabilities, and explicit workspace
  reload. Read-only sibling roots and query-time trust escalation remain blocked.
- Corrected document symbols to select declarations in the requested document,
  including merged namespaces and partial types.
- DockPipe core protocol/process, Roslyn worker, mixed-worker integration,
  lint and repository checks passed locally. The complete macOS ARM64 packaging
  gate passed 22 protocol tests, official MCP SDK checks, trusted worker tests,
  and a packaged C++ MCP-to-Roslyn .NET 8 fixture with exact semantic positions,
  warning status, reload, trust/root boundaries and runtime-only SDK diagnostics.
  Extracted tar and MCPB smoke checks passed.
- Qualified local tar: `freeflight-osx-arm64-2181a6b38a40fe55.tar.gz`, SHA-256
  `a63e9f15abb367b60d22c80bbefbdd19e4b44ac7420c1c21579e1577c7450dd5`.
  Generated receipt/log: `bin/.local/trusted-repair-package.log`.
  These dirty-source artifacts are local test outputs, not releases.
- Four full-bundle paired sessions against a verified same-source Mac rebuild
  of 57851e3 passed exact semantics, immediate add/remove/freshness and ancestor
  symlink boundary checks. Per-refresh ancestor-check deduplication reduced
  pooled medians 34–37%, but p90 regressed; startup improvement is unproven and
  sampled RSS is effectively unchanged. The slower Refresh mode is unresolved.
  See [hot-path evidence](hotpath-performance.md); this is not a competitor win
  or production performance qualification.
- Windows/Linux and the reported private solution were not tested this round.
  Hosted CI and release qualification are pending. The existing published
  preview does not contain these repairs. See [unreleased notes](unreleased.md)
  for configuration, reload behavior and security/fidelity limitations.


## 2026-10-20 — Bounded hot-path disposition and repair requalification

- Retained the original two-session-per-version comparison: 40 correlated warm
  samples per operation per version. Outline/definition/reference p90 increased
  2.091/2.211/2.035 ms (31.8%/34.1%/27.2%). Both experimental sessions were slower
  at p90 than either baseline session, but this small experiment does not establish
  population significance or a cause. Diagnostic controls did not consistently
  reproduce the slow Refresh mode; no additional favorable timing run replaces it.
- With no evidence-backed correction, reverted only the per-refresh ancestor-check
  optimization. Refresh and CheckPath match 57851e3 exactly. Functional trusted-load,
  trust/configuration, reload/status and document-outline changes remain intact.
  Preserved the isolated experiment in `bin/.local/experimental-hotpath-only.patch`.
- Ran DockPipe package.native once after the revert: passed 22 protocol tests,
  official MCP SDK checks, bundled safe/trusted Roslyn suites, exact definitions,
  references/outlines, file add/remove/rename and preserved-metadata refresh,
  cancellation/recovery, trust/root boundaries and controlled net8.0 project tests.
  Extracted tar and MCPB verification passed. No post-revert speedup is claimed.
- New local tar: `freeflight-osx-arm64-4e5ae6a0724f4d09.tar.gz`; MCPB:
  `freeflight-osx-arm64-feb9fea0aee8279d.mcpb`. Exact hashes and evidence are in
  `bin/.local/trusted-repair-without-optimization-receipt.json`; package log is
  `bin/.local/trusted-repair-without-optimization-package.log`.
  Earlier experimental artifacts remain preserved but are not the retained repair.
- Read-only inspection found an existing local Colima ARM64 VM, stopped. Its local
  Docker daemon is unreachable, so cached Linux images/toolchains were not verified.
  There is no currently usable verified local Linux qualification route. No VM
  start, installation, provisioning, remote-host access or active config change
  occurred. ARM64 container availability alone would not establish Linux x64
  qualification or compatibility with the operator's private solution.
- Work remains uncommitted/unpublished; Linux/Windows/hosted CI and operator project
  checks remain pending. No automatic approval denial or uncertain mutation occurred.


## 2026-10-20 — Functional repair CI authorization

Jamie authorized committing/pushing the reviewed functional repair on js/dev and
opening a draft PR to dev for exact-head Linux/Windows/macOS checks. Protected
merges, releases, package publication and credential/client changes remain on hold.
The unfinished NuGet/npm proof and local diagnostic benchmark tooling are excluded
from the repair commit. Rejected experimental runtime changes remain reverted.


## 2026-10-20 — Windows project-path CI correction

Repair 5d74198 was pushed to js/dev and draft PR #23 opened to dev. Exact-head
Windows CI exposed two protocol failures: `/App.csproj` is rooted but not absolute
on Windows, and missing project paths in a Unicode workspace could terminate the
server while reporting a native filesystem error. Startup and request selections
now reject any root component (including drive-relative paths); canonicalization
uses an error code and a controlled UTF-8 message. Tests cover Windows drive,
root-directory and UNC forms and retain missing-file/recovery checks. This narrow
fix follows the authorized repair/CI scope; packaging experiments stay excluded.

### Trusted repair promotion and release collector regression (2026-10-20)

Repair e2c4379 passed CI 39371768117 and CodeQL 39371768265, then promoted
through PRs #23, #24 and #25 with all required checks. Master ea139ac preserves
source tree c4540b8d9afce40e4388822dae855baa47f6802f. Explicitly approved preview
publication has not occurred. Read-only release verification 39374125749 failed
before publication because native artifact collection expected flat ZIP entries,
while the current CI multi-path upload places archives under `packages/`.

The collector now accepts that exact prefix or the historical flat layout, rejects
normalized collisions/traversal/special files, validates all entries before writes,
and refuses existing outputs. Release-policy regression tests cover both layouts
and rejection paths. This automation-only correction requires fresh hosted
qualification and normal promotion; it does not change the language runtime.
Local NuGet/npm proof and profiling tooling remain excluded. Existing preview
artifacts and tags are preserved; no client configuration or private project changed.

### Promotion event recording delay (2026-10-20)

Collector correction ad8acd5 passed full push/PR CI and CodeQL and promoted through
PRs #26, #27 and #28. The targeted production website rerun resolved a stuck
required-check record without bypassing protections. Hosted release verification
39376995721 then rejected PR #28's merge evidence: merged_at was 05:49:54Z and the
single timeline merge event was recorded at 05:49:55Z. The event's SHA and URL
correctly identify feb3393; its canonical commit response has ea139ac and the exact
PR head 013811b as ordered parents. Failed logs and original records were retained.

The follow-up accepts nonnegative event-recording delay up to a conservative
60-second audit limit and corroborates the merge through the canonical commit API:
exact SHA/repository URL, two canonical parents, and the PR head as second parent.
This is not a claim that GitHub guarantees that latency bound; larger/invalid delays
still stop for review. Unique timeline evidence, same-repository branch identity,
qualified-source ancestry and identical-tree gates remain. Regression fixtures
include the observed public PR #28 record shape and wrong-repository/commit/parent
cases. Publication remains pending fresh qualification and protected promotion.


### Trusted preview publication and source-folder follow-up (2026-10-20)

Source 1997d38 passed hosted release verification 39379428880 after normal protected
promotion through PRs #29, #30 and #31. The public prerelease
`v0.1.0-preview.20261020.trusted.1997d38` and all four assets were anonymously
retrieved and verified. Linux x64 archive SHA256:
`ab4d7f2312b56ed54870f688384f86b2dde470a42889f3820657c4384aa21048`.
No production website was activated by that promotion.

The follow-up implements a single startup `trustedRoots` array as both access and
trusted project-loading permission. Existing `roots` policies remain compatible.
File routing examines only ancestors to identify a repository or project boundary;
startup does not scan or evaluate every repository. Workspace-wide requests require
an explicit workspace selection. Ambiguous solutions/projects expose candidate paths
and their workspace root, resolved with `workspace.open`, not MCP config changes.

DockPipe core.build/core.test and lint/repo.check pass locally. The packaged MCP
fixture verifies two source roots, a nested Architecture.sln, identical symbol names
in different repositories, new projects without restart, changed-file diagnostics,
TS/JS navigation, explicit ambiguity selection and unauthorized/symlink boundaries.
The official SDK client and existing worker semantic/cancellation/resource checks
also pass. Evidence is retained under bin/.local/source-roots-package*.log.
This is local macOS ARM64 evidence; new hosted platform qualification and a report
checkpoint precede any promotion/publication. Client configuration and private
repositories remain untouched; website work and performance experiments are excluded.

### Windows routing fixture encoding (2026-10-20)

Hosted run 39381056310 exposed a Windows-only failure in the new protocol fixture:
its Python echo worker decoded UTF-8 JSON through the default Windows text encoding,
corrupting the Unicode workspace name. The fixture now explicitly configures both
streams as UTF-8, matching existing worker fixtures. The exact path assertion remains
unchanged. This correction changes no server/worker implementation. Local DockPipe
core.test passes; fresh hosted Windows qualification is required. Original CodeQL
run 39381056453 passed. No promotion/publication is authorized by this test correction.

### Read-only external compiler inputs (2026-10-20, unreleased)

The reported Linux preview failure remained applicable after source-folder routing:
trusted graph construction applied the workspace path check to every compiler source.
An authored nested-solution fixture reproduces the old bundle's Path escapes workspace
failure with Test SDK 16.0.1 and 17.8.0; ordinary sibling-reference controls load.
Independent MSBuild Compile-item evaluation identifies each SDK Program source as
its sole external input. The old error itself does not report the rejected path;
the receipt preserves this distinction instead of overstating the evidence.

Trusted graph loading now catalogues exact external compiler sources for bounded
read-only analysis. Query roots and editable paths remain unchanged. Shared external
sources retain/update all compilation contexts. Rename that would touch an external
source refuses the complete preview. Symlinks/reparse components are rejected;
Unix nonblocking/no-follow opens reject nonseekable inputs without waiting on a FIFO.
Structured rejection details include operation and path without source contents.

DockPipe workers.roslyn and complete native package qualification pass locally on
macOS ARM64, including both real Test SDK versions, automatic trustedRoots routing,
explicit nested selection/reload, legacy startup project, exact generated-source
navigation, semantic refresh in two contexts, external rename/query refusal,
symlink/FIFO tests, existing safe-source/trusted tests and official SDK compatibility.
Artifacts: freeflight-osx-arm64-9115485187654f4f.tar.gz and
freeflight-osx-arm64-fe6471cd983e100e.mcpb (local only). Logs/receipts remain under
bin/.local/external-*.log and bin/.local/reports/external-input-*.json.

Local Linux container execution was unavailable because the existing Docker daemon
was not running; no daemon/infrastructure reconfiguration was attempted. Ubuntu22 CI
runs the existing package.native workflow, which now invokes DockPipe
integration.external.baseline on Linux x64 against the checksum-pinned public
1997d38 preview before testing the corrected fixture. Other native matrices run the
corrected fixture through the same package.native operation. Hosted evidence is pending at
this commit. No private project, dependency, MCP config or active session changed;
no promotion/publication is included in this fix. Operator verification against the
original Linux solution and failing test project remains an acceptance step.

The initial development push was rejected because the existing GitHub credential
cannot update workflow YAML. It did not update the remote branch. The unpublished
commit was amended to leave CI YAML unchanged and invoke the baseline from existing
DockPipe package.native composition instead. No credential scope was expanded.

## 2026-10-20 — Consolidated dependency compatibility review

The user requested an isolated consolidated draft PR. The review branch starts at
`a446d375906134ad88ff38fad0720d21bae5e9ba`, preserving the qualified external compiler
input repair. TypeScript 6.0.3 retains the classic JavaScript Language Service API
and passes all 34 current worker tests on macOS ARM64 with Node 24.22.0 through
`dockpipe --workflow workers.typescript`. The pinned manifest and lockfile use the
official registry tarball and SHA-512 integrity. Combined qualification is pending.

PR #6 (`0b9be272f755910fb793c1a0b9e16c59232abf7f`) remains held: TypeScript 7.0.2
exports version metadata at its root and separate unstable native APIs, not the
classic Language Service consumed by this worker. No backend migration is included.
PR #18 (`f2e4c0e2ebd64a0483da79e276d2529dd42509e3`) remains held: the official
StringTools 18.11.0 buildTransitive target explicitly warns that net10.0 is unsupported
and requests net11.0. Job 118403733498 confirms build/basic worker tests pass but
`integration.real` rejects that unsupported framework warning during trusted loading.
Retain StringTools 17.14.28 with the aligned Microsoft.Build 17.14.28 references,
ExcludeAssets=runtime and PrivateAssets=all; no warning suppression or target bump.

PR #19 (`5297978a530e56933cb214cb608ffb9003b2e25d`) has ten successful checks. Its
five setup-python replacements use the verified v7.0.0 commit
`5fda3b95a4ea91299a34e894583c3862153e4b97`. Those changes are prepared locally for
combined testing but publication is pending the existing workflow-write permission
boundary. No credential or permission change, merge, closure or release is authorized.

Local combined qualification completed on macOS ARM64 with Node 24.22.0, .NET
SDK 10.0.402 / runtime 10.0.13: core tests, 34 TypeScript tests, Roslyn safe/trusted
suites, real MCP integration, real-project integration, official MCP SDK, lint,
strict dependency audits (no findings) and registry schema validation passed.
The native package exercised both external compiler-input fixtures (Test SDK
16.0.1 and 17.8.0), including routing, read-only definitions and selection/reload;
both passed. Local site compilation lacks Qt/WASM tooling; hosted site jobs remain
required. A separate current-baseline TypeScript 7.0.2 probe passed 6/34 and failed
28/34 tests (missing classic API, including ts.sys).

Draft PR #32 targets js/dev and is textually mergeable. Hosted five-platform/site
qualification is pending; promotion policy and CodeQL passed on its initial head.
No remote js/dev changes were made. The unpublished setup-python patch remains a
separate local deliverable pending an authorized workflow writer.

## Approved .NET 11 RC2 combined qualification (2026-10-20)

The user explicitly requested .NET 11 RC2 in draft PR #32. The worker now targets
net11.0 with pinned SDK 11.0.100-rc.2.26504.105 (prerelease explicitly enabled),
StringTools 18.11.0 and TypeScript 6.0.3. Original net8/net10 project fixtures and
legacy Framework targets remain unchanged. This supersedes the earlier StringTools
hold; TypeScript 7 remains held because 28/34 current API tests fail.

On macOS ARM64, the complete DockPipe check and package.native workflows passed
with .NET 11 RC2, including locked restore, zero-warning build, trusted real-project
loading, audits, self-contained package semantics and both external Test SDK input
fixtures (16.0.1 and 17.8.0). Both Roslyn build hosts remain in the native package.
Windows qualification now additionally verifies packaged non-SDK 4.7/4.8/4.8.1 and
SDK-style net48; these new Windows cases await hosted execution. Receipts explicitly
distinguish the in-process Locator from Roslyn's remote build-host selection.

The user confirmed saving workflow permission on the existing token. The consolidated
workflow changes include the five setup-python v7 replacements and CI's exact RC2
SDK pin. No authentication routing or credentials are replaced by this work.
The preceding .NET 10 head 3a8ff3f passed all ten hosted checks, including all five
platforms, both sites and CodeQL. A fresh hosted run must qualify this RC2 revision.

RC2 hosted qualification exposed an old-preview baseline mismatch: SDK 11 writes
MSBuild binary logs newer than the checksum-pinned historical preview can read.
Linux ARM64 and macOS RC2 qualification passed, while x64 baseline control failed
before reaching the intended external-input rejection. CI now provisions SDK
10.0.402 alongside RC2, and only the historical baseline fixture pins 10.0.402 in
its disposable global.json and asserts that selection. Corrected fixtures remain
on RC2. No rejection assertion is weakened. Both current packaged external-input
cases pass locally after making setup/server working directories explicit.

## Authorized corrected preview publication (2026-10-20)

After fresh verification of all ten successful checks at ace0907, the user approved
merging PR #32 and publishing the corrected preview. PR #32 merged to js/dev as
7c73efd. VERSION/server metadata now explicitly identify 0.1.0-preview.20261020.rc2
so existing release automation marks the publication prerelease. Qualification,
js/dev -> dev -> staging -> master promotion and public-byte verification remain
mandatory. No bot PR closure, website deployment or Registry publication is included.

## Staging scope correction and production preparation (2026-10-20)

The owner subsequently paused master promotion and production publication, requested
a downloadable staging prerelease and live staging website, and approved the exact
staging hostname DNS/HTTPS/tunnel route. Production wiring is requested in advance,
but production activation and its specific ingress/security changes are not approved.
These later instructions supersede the publication scope above.

PRs #32, #33 and #34 merged; staging is 0b2b7e4 with the exact tree of qualified
source 6e7b9a5. CI push run 39433227935 and CodeQL 39433227841 passed. Linux and
Windows archives, MCPBs and corresponding Qt sources are prepared locally; no new
release or site deployment is claimed. Master remains at the prior 27fba35.

The site.deploy.prepare workflow validates local artifact/audit bindings and
promotion identity, emits isolated Compose wiring, and rejects prerelease inputs
for production. It performs no remote mutation and cannot authorize deployment.
Existing operator access, live preflight and ingress activation remain outstanding.

DockPipe site.deploy.prepare passed against the downloaded, hash-verified staging
container/audit/source artifacts for 6e7b9a5 and emitted a non-authorizing preparation
receipt. Five rejection tests cover unpromoted source, prerelease production,
wrong-environment archives, changed archives and symlink inputs. repo.check passed.
No production candidate has been prepared or activated.

## Pipeline-only staging delivery implementation (2026-10-20)

The owner explicitly rejected browser/manual uploads and requested staging delivery
through pipelines. PR #35 now adds a staging-push publisher, a published-asset site
collector, and DockPipe bundle/send/receiver workflows with scoped activation,
exact-byte/source probes and rollback. A separate manual production-site workflow
requires stable published release identity and matching master ancestry/tree.
The staging policy does not weaken the production promotion chain or dispatch gate.
Unique staging tags preserve earlier releases; master is not promoted.

The receiver requires its own approved identity, pinned host key and installed
fixed command; those grants are not created by this code. DNS/HTTPS routing was
approved for staging, but operator access and receiver identity/setup remain
unavailable. Offline tests establish rejection/rollback behavior, not deployment.

## Cloud architecture alignment hold (2026-10-20)

The owner requested matching DockPipe Cloud's actual provisioning and delivery
workflow. Comparison against Cloud staging 4f55a5a identified a material difference:
Cloud uses state-owned identities and an unprivileged static receiver; PR #35
proposes manual setup and privileged container activation. The manual installation
procedure is withdrawn pending the documented shared implementation alignment.
No provider/state reads, Cloud edits, infrastructure mutation or PR promotion
occurred. Existing policy tests do not establish architectural acceptance.

## Unprivileged static delivery implementation (2026-10-20)

Replaced Docker/Compose activation with a bounded static bundle, fixed allowlist,
unprivileged receiver, atomic link switching and verified rollback. CI uses local
health; coordinated bootstrap owns operator-private HTTPS readiness. Added a
plan-first DockPipe entry point and pure additive infrastructure policy. Prepared
an isolated, unpushed Cloud extension reusing its SSH/provider/exact-plan apply
helpers, state-owned release identity and additive tunnel configuration. Provider,
state and host operations were not run. No credentials or permissions changed.

Fixed hosted Windows policy-test import failure by deferring the Unix account API
until privileged host installation. Added DockPipe infra.terraform.validate and
completed credential-free, backend-disabled Terraform schema validation. Existing
Docker daemon is stopped and was not started; disposable Linux bootstrap validation
remains a separate CI fixture gate. Architecture is unchanged following owner acceptance.

With explicit workflow-push approval, added the disposable Ubuntu bootstrap CI job.
The first run passed all real host/SSH/rollback/isolation checks (job 118835315216,
run 39482701813). No fixture was executed on the operator Mac or staging host.
Remaining native/site qualification is monitored separately from deployment gates.

## 2026-10-20 — First-level staging hostname

Changed staging build/delivery/bootstrap contracts to `freeflight-staging.dockpipe.com`
under the approved hostname decision. Added the bounded `infra.hostname` workflow
with pinned operator SSH, exact old-file hashes, inactive-site guard, Nginx validation
and rollback, plus existing-service preservation. Local `release.policy` passed
89 tests including hostname migration scenarios; hosted disposable Linux coverage
now exercises the real migration before delivery/rollback. Live verification and
latest-head hosted qualification are recorded separately after execution.

Live hostname migration completed through the bounded workflow: pinned host files
matched reviewed hashes, Nginx reloaded, existing services were preserved, and the
new first-level hostname passed certificate validation. HTTPS health returned 200
through the routing workflow; an independently denied caller returned 403. Origin
checks returned 200 for the operator, 403 for a disallowed client and 404 for the old
hostname. Obsolete Cloudflare entries were removed after verification. Delivery
remained disabled and no site was activated. Disposable Ubuntu migration CI passed.
The first Windows run exposed POSIX mode assumptions in the filesystem fixture;
that fixture is now explicitly POSIX-only while byte/hash rejection tests run on
all platforms. Actual installer/migration coverage remains in Ubuntu CI.

Promotion push qualification exposed Nginx's asynchronous reload in the disposable
hostname fixture: the first request could reach an old worker. The prepared fixture
correction polls the required new-host 200 and old-host 404 outcomes for at most
five seconds without repeating any mutation. Both outcomes remain mandatory.
Publication of this test-only correction is pending explicit approval; no new
qualification result is claimed.

## 2026-10-21 — Local design and documentation correction

- Replaced the flat green landing renderer with independently authored structured
  QML, light-blue/dark-blue palettes, persistent theme selection, platform download
  cards and source-backed guide navigation. Removed unsolicited competitor copy.
- Inspected Cloud's bounded docs importer and semantic reader pattern. FreeFlight
  imports seven maintained public guides with revision/hash provenance, sanitizes
  Markdown, and supports search, navigation/history and code copying. No private
  reference source or product claims were copied into the public repository.
- Verified Cloud's /#company route; Company destinations are selected at build
  time for staging and production. Preserved receiver, publication and access machinery.
- Built both environment variants locally. Desktop/mobile light/dark rendering,
  theme persistence, source-guide integrity, contrast, docs search/history/copy,
  fallback content and Company links passed DockPipe site.test. Review screenshots
  are generated locally; this correction has not been deployed or merged.
- M6 review preview is loopback-only. A dedicated draft PR is the review boundary;
  production and master remain untouched.

## 2026-10-21 — RC2 warm trusted-query investigation on isolated M6 checkout

Pinned c2a55dde; confirmed repeated whole-graph ancestor checks before snapshot
reuse and core caching of pre-open refreshStats. Native 433/5,845-file project
fixtures, three alternating process sessions/version/graph and private stage
profiles completed. A leaf-FileInfo experiment passed correctness but showed a
77–79 ms p90 in one full-graph session despite favorable pooled medians. Saved its
patch and reverted runtime code; retained trusted non-target leaf/ancestor symlink
and missing-input tests plus `docs/rc2-warm-refresh-investigation.md`.

Native safe-source/trusted suites and supplemental trusted mutation/overflow
checks passed with host watcher/pipe access; original sandbox failures retained.
Repository validation asset passed using isolated PyYAML; DockPipe wrapper's shared
state chmod was blocked by sandbox. No Docker services, Linux host, Biztraak,
active MCP settings, site/Cloud work, publication or deployment changed. Runtime
performance qualification remains open; full syscall and platform matrix absent.

## 2026-10-21 — Bounded RC2 refresh follow-up

Equivalent default-runtime sessions reproduced the leaf-only slow mode. Separate
CPU/GC/path profiles exclude source rereading and large GC pauses for measured
slow samples; tiering-off and PGO-off diagnostic copies removed the long early mode,
but exact method attribution remains unproven. No production runtime setting changed.
Ancestor sharing alone also had a p90 regression and its patch is preserved.

Retained a combined request-scoped trusted snapshot-admission/leaf-metadata fix;
all source reads under the optimization receive uncached full validation before
open. External inputs, force-all previews and watcher-unavailable fallback retain
their existing paths. Native suites, additional external-input regressions and
trusted mutation/overflow checks passed. A generated deterministic pre-read directory
swap rejected the escaping symlink with zero additional bytes read and recovered.

Three short and three longer candidate full-graph sessions improved per-session
p90; small-graph reference p90 regressed in one session and remains documented.
All 2,880 measured combined-comparison responses passed. Full receipts, rejected
experiments, controls and proof obligations are in `docs/rc2-warm-refresh-followup.md`.
No push, merge, deployment, Docker/service action or unrelated workspace change.

## 2026-10-21 — Workflow-owned residual refresh investigation

Added `benchmark.trusted` and its focused transaction-qualification workflow with
workflow-local assets derived from the prior synthetic fixtures/drivers. Preparation
pins source hashes/SDK/builds; qualification reuses native suites; ordinary fresh
sessions and diagnostics remain separate. Raw JSON, tails, GC/JIT observations,
expiry, median/p90/max and unfavorable comparisons are retained automatically.
The identical-source control exposed large small-graph noise and remains recorded.

A bounded local candidate avoids repeated lexical reconstruction for already
canonical trusted graph keys while preserving fresh leaf checks, and stages only
trusted snapshot/hash deltas before commit. Full uncached read validation remains.
The test-only transaction guard verified all-or-nothing failure behavior for the
exercised failures. First full-graph comparison improved ordinary outline medians
from 12.7–13.4 to 8.4–8.6 ms. Small-graph outline p90 and expiry regressions remain
explicit; this is M6 synthetic evidence, not the supplied Linux/Biztraak retest.
See `docs/rc2-residual-refresh-investigation.md` for exact evidence and limits.
No new push, merge, publication, deployment, service or active MCP change.
The final five-stage workflow repeat also passed: 960 ordinary and 320 diagnostic
measured responses, native suites and transaction guards. Full-graph outline
medians were 12.58–12.76 ms baseline versus 8.62–8.87 ms candidate; small-graph
reference p90 remained unfavorable in two sessions. Both workflow YAMLs validated.

## 2026-10-21 — Bounded trusted-refresh sprint

Retained the serial lexical/metadata/read-reuse checkpoints and measured four-way
metadata admission against two/eight-way alternatives. Two workers worsened p90;
eight improved full-graph latency modestly but increased diagnostic CPU and some
small-graph tails. Four remains the bounded candidate, serial below 256 files.
The crossover run retains the 16-file definition median/p90 regression, while
256/433-file median and p90 improved across all measured operations.

Extended the existing workflow with padded sources, configurable exact references
and search results, CPU/runtime provenance, precise diagnostic allocation counts,
compact comparisons/tail observations, and an optional existing-client MCP pass.
A generated transaction-only ancestor-swap seam proved uncached validation rejects
an escape after admission before reading bytes. Expanded native suites, core tests
and the actual worker project through MCP passed. Final baseline and endpoint
comparisons remain pending at this checkpoint. No remote mutation yet.


Closing paced qualification changed the selection: four-worker admission doubled
observed diagnostic CPU, regressed full-graph search in both final paced sessions,
and regressed outline p90 in one. Its unpaced gains and all unfavorable results
remain in the sprint record. Program.cs is restored exactly to serial checkpoint
`3084d82`; lexical/metadata-object reuse, staged deltas and fresh-read decoding
reuse remain. Final selected-runtime shipped-baseline and MCP qualification are
running before authorized staging promotion. No new optimization is being added.

Final serial qualification completed: 4,800 ordinary worker, 1,600 diagnostic and
4,800 MCP measured responses passed across three fresh sessions per variant/graph.
Full-graph endpoint median/p90 improved in this repeat; one worker-only outline
p90 regression remains retained. No Linux rerun or Glider win is claimed. The
selected runtime is exactly the measured serial checkpoint, with no new runtime
change after qualification. Hosted platform checks and staging delivery follow.

## Same-machine Glider comparison (2026-10-21)

Published FreeFlight `97c1342d9234` and official Glider 13.3.0 completed the local
`benchmark.trusted.glider` workflow: 24 fresh processes, both synthetic graph sizes,
unpaced and paced runs, all 9,600 measured semantic checks passed. Complete ranges
are checked where exposed; missing Glider fields and cached-key interaction are
disclosed. All maxima and setup failures are retained. Glider leads tiny operations;
broad-search ordering reverses with cadence. No runtime or remote changes.
See [full evidence and repeat command](glider-head-to-head.md).

## Glider-target local iteration (2026-10-21)

Scratch reuse passed worker/native security, cancellation, mutation and transaction
qualification plus 7,200 three-product MCP semantic checks. Full-expiry diagnostic
allocation fell 48.0 to 21.7 MB, but ordinary latency remained mixed and several
p90/max values regressed. Candidate rejected for latency; shipped runtime restored.
The rejected patch, raw failures and all measurements remain local. See
[iteration evidence and design proof obligations](glider-target-iteration.md).
No push, PR, release, deployment or active configuration change.

## Fresh Darwin metadata batching (2026-10-21)

Request-local bounded native metadata batching passed focused malformed-record,
ancestor replacement, symlink, resource, cancellation and descriptor lifetime
proofs plus existing worker/native semantic, security, mutation and transactional
qualification. All 4,800 ordinary worker, 1,600 diagnostic and 7,200 three-product
MCP measured responses passed. This M6/APFS candidate improves MCP steady-state
median/p90 across both synthetic graphs and cadences in this repeat. It does not
beat Glider on tiny queries or unpaced search; expiry, extra allocation and the
worker-only paced-search regression remain documented. Linux/Windows native
qualification and other filesystem qualification are not claimed. Local only.
See [complete evidence, failures, session tails and commands](fresh-metadata-batching.md).

## Expiry scheduling and Glider behavior (2026-10-21)

The bounded macOS internal-read candidate preserves the source/hash/validation
contract while avoiding a second thread-pool work item per read. Pinned runtime IL
and focused cancellation/error-order proofs passed, along with existing native
security/mutation and five failed-refresh guards per variant. Worker qualification
passed 2,400 ordinary and 800 diagnostic responses; the native shipped/candidate/
Glider comparison passed 7,200 steady-state checks in 36 fresh processes. Full-graph
post-idle median improved 180.55 to 158.33 ms versus shipped; Glider was 3.47 ms.
Worker p90/search regressions and all tails remain in the evidence. No universal win.

Twelve multi-case and twelve quiescent fresh-process behavior sessions passed.
Glider synchronized one file after a metadata-preserving edit from a zero-event
state, on both graph sizes; repeated/distinct queries remained similarly fast.
Both products briefly returned old dependency results before watcher invalidation.
The main measured gap is FreeFlight's mandatory whole-graph refresh work, not slow
outline semantics. Skipping unchanged non-target validation would change the
existing contract and was not implemented. All work remains local. See
[expiry qualification](expiry-read-scheduling.md) and
[comparative behavior, limitations and design boundary](glider-behavior.md).

## Opt-in incremental validation (2026-10-21)

Resumed on the connected M6 from `789ba8d` after the user approved affected-file
validation with strict mode retained. `repo.check` passed after granting the local
DockPipe state-directory access required by the sandbox. Inspected Nucleon's
architecture read-only at `de9ba1c`; transferred general immutable-index, bounded
pending-work, deterministic-order and private-staging concepts without importing
code or ML assets. Implemented an explicit startup mode and generated missed-event,
overflow, concurrency, restored-timestamp, cross-project, cancellation, resource,
external-input and path-race proofs. `incremental-v1` and `incremental-v2` passed
qualification and repeated worker measurements; both retain a worse post-idle
recovery cost. `incremental-v3` retains fresh reads while restoring request-local
batch admission during full sweeps and passed final qualification. The native three-product comparison also passed
all 7,344 measured semantic checks. Mixed outcomes remain explicit: near-parity
outlines, slower definitions, costly expiry and worse paced search versus shipped.
See `docs/incremental-validation.md` for per-session-derived tables and receipts. All changes
remain local; published branches, active MCP, Biztraak and other services untouched.

## Guarded search and owned-response controls (2026-10-21)

Profiled the paced regression using the existing trusted workflow and pinned
Roslyn source. Declaration prechecks remained expensive; an unrestricted bypass
failed the `Finalize` differential oracle and was rejected. A guarded bypass
passed 104 exact comparisons plus cold-negative and cancellation checks, but its
worker-only gain did not fully translate to MCP. An isolated response-construction
diagnostic found redundant C++ JSON copies; an ownership candidate preserved
serialized bytes while reducing allocations. Combined and response-only matched
native matrices both passed semantic gates but retained unfavorable p90 cells.
Neither became an accepted runtime winner. Preserved candidates 5d14a4a/5c44c97,
restored d8232ec runtime, and retained raw receipts and workflow additions. The
missing-CMake setup failure was preserved and recovered with the installed CMake
path. No push, release, deployment, active MCP or service change occurred.

The next source/profile work should resolve native MCP scheduling/response costs
before selecting a latency tradeoff, and separately prove any bounded parallel
recovery design. No watcher-only, TTL-extension, deferred-response recovery or
unmeasured idle maintenance shortcut was taken. See `docs/compilation-search.md`.

Closing qualification passed in `bin/.local/benchmarks/trusted/restored-runtime-final`: worker/security/mutation gates, all 16 incremental fault checks, metadata/read proofs and five failed-refresh state-preservation cases per variant. Baseline/candidate worker source hashes are identical to d8232ec. `bin/.local/glider-comparison/response-ref-replay-qualification` passed native worker/core gates with zero timed processes; its pinned core source hashes exactly match the measured response-only control.

## Native MCP attribution pass (2026-10-21)

Resumed from fb19231 with d8232ec runtime. Added serial DockPipe identical-binary
and response-only controls, shared worker binaries, rotating query order, generated
native stage/CPU instrumentation, client GC/parse observation and ID-based joins.
Completed 32 ordinary and eight diagnostic processes; all 12,960 measured semantic
checks passed. Retained query-position effects, A/A variability, all maxima and
mixed candidate outcomes. Search gains did not qualify a general runtime winner.
Recovery remains a complete content sweep, dominated by opens/path validation;
documented an exact completion-order accounting counterexample and the ordered
reservation/cancellation proof needed before parallel reads. No parallel candidate
or weaker freshness contract was introduced.

Final log review found a real qualification gap: both diagnostic trusted-worker
tests printed an EOF cancellation-source disposal exception despite successful
Python exit. Added a fail-closed log gate and an additive audit receipt marking
those two conditions failed; preserved the original raw/completion receipts and
did not call the diagnostic gates clean. The unchanged source has a shutdown
cancellation/disposal race, now documented for a scoped deterministic correction.
An ancillary read-only CPU-summary command initially treated a dictionary as a
number; corrected its field access without rerunning or changing measurements.
Runtime, active MCP, Biztraak, remote branches and services remain untouched.

Closing staged `repo.check` and Python syntax checks passed. The six-condition log
audit correctly accepts the four ordinary logs and rejects both diagnostic crashes.
Production `src`, `include` and `workers` have no diff against d8232ec.

## Deterministic shutdown repair (2026-10-21)

Forced capture/completion/disposal/cancel interleavings reproduce the defect in
the actual ordinary Program and generated diagnostic Program. Added a small
request cancellation lifetime lease, retaining callback exceptions and avoiding
locks across callbacks. Before/after EOF, shutdown and explicit cancel proofs
passed their expected outcomes, plus five adversarial lifetime contracts. Hardened
worker test teardown exit checks while retaining crash-log rejection. Full local
worker/security/mutation, 16-case incremental and transaction qualification passed
in `shutdown-lifetime-v1`. No freshness/validation/recovery contract changed.
Prior failures remain retained; ordinary benchmark control qualification follows.

Native ordinary and generated diagnostic preparation passed, including core
protocol/process checks and the retained crash-log gate. Added balanced predecessor
ordering, measured inter-query gaps and identical-binary controls. The first setup
attempt stopped before timing because the adapter required a worker timing summary;
added an explicit qualified-only receipt option without weakening worker or
transaction gates, and retained `position-lifetime-v1`.

`position-lifetime-v2` completed the 16-process lifetime comparison and eight
fixed/balanced controls before executor handle loss interrupted the final spacing
condition. Read-only escalated process inspection confirmed no surviving task
processes. Preserved one complete process and the partial directory; unflushed
partial timings were unavailable. Repeated only that four-process condition under
`position-lifetime-v2-aa-equal-gap-recovery`. Added fail-closed completion review,
source/parameter equality checks and an expected rejection of the partial condition.

Because that spacing run followed the interruption, added a bounded four-process
within-process cadence crossover in `position-lifetime-v3-crossover`, with alternating
four-round balanced blocks. All 32 complete comparison/control processes passed
10,240 steady and 128 idle semantic checks; the interrupted complete process remains
separate. Actual gaps and boundary carryover are recorded. Cadence changes service
time strongly in unchanged processes, but the OS/runtime mechanism and independent
predecessor/position effects remain unresolved. Before/fixed performance cells are
mixed and retained; no speculative optimization or parallel recovery was added.
See `docs/query-position-controls.md` and `position-lifetime-v2/final-review.json`.

Closing staged `repo.check`, Python syntax validation and final receipt workflow
passed. Forty-four new qualification/MCP logs contain no unhandled exception;
runtime source remains exactly the scoped `6a06b1d` repair. No publication occurred.

### 2026-10-21 — bounded recovery pre-open rejection

From clean `a74167f`, added `benchmark.recovery.proof` and a source-extracted local
.NET probe. Serial admission avoids a later FIFO after the first file's size error;
widths two/four remain blocked while draining despite cancellation. The harness
contains and records these expected negative outcomes. v1 scheduling-delay and v2
countdown-barrier receipts are both retained under `bin/.local/benchmarks/recovery-proof`.
All six two-file completion schedules are recorded; three expose shared-counter
error-path changes. No runtime optimization accepted, no additional timing matrix
claimed, and no existing qualification silently extended to a parallel candidate.
The exact limitation and alternatives are in `docs/recovery-parallel-proof.md`.
Initial system-Python preflight failed for missing PyYAML; existing perf-venv
preflight passed. Runtime/lifetime fix and all prior performance evidence preserved.

### 2026-10-21 — macOS handle admission feasibility

From `7f57cc7`, added `benchmark.recovery.handles`. Corrected two tested assumptions:
NOFOLLOW plus NOFOLLOW_ANY returns EINVAL; EVTONLY regular handles are readable on
this host. Both failures retained. Final native probe covers special files, leaf and
ancestor replacement, inode identity/read races, timestamp-restored changes,
cancellation and fstat faults, plus width-two/four FIFO/cancellation drain. No
content reads on rejected inputs; no retained owned descriptors. Final frozen
receipt: `bin/.local/benchmarks/recovery-handles/handles-qualified/result.json`.
FIFO-specific feasibility established; no general syscall termination claim and
no .NET/runtime integration, benchmark claim or remote action. Serial runtime and
accepted lifetime fix remain unchanged. See `docs/recovery-handle-feasibility.md`.

### 2026-10-21–22 — serial handle recovery prototypes and retained tradeoff

Developed `b04d21f`, then recovery-only `c3ae753`, against runtime `6a06b1d`. The
native handle primitive removes repeated pre-read pathname walks while retaining
fresh reads, sorted byte accounting, external handling and transactional state.
An added root-replacement negative control failed on the initial fallback; making
kernel ELOOP terminal passes the strengthened proof. The baseline legacy root walk
also accepts the negative control; no claim of race-free legacy path security.

Two local worker qualification sets passed semantics/security, all sixteen
incremental fault cases and five failed transactions per variant. The cleanup
probe's initial descriptor-number oracle failed and was replaced with owned-handle
state; that failure and the root-before failure remain. Native MCP comparisons,
controls/repeats and separate profiles completed 54 fresh processes and 8,856
measured semantic checks. The original two-source diagnostic setup was rejected
before timing, then explicitly resumed with separate source profiles; its failure
is not relabeled successful.

Refined full post-idle medians: 158.782→143.227 ms unpaced and 157.967→134.446 ms
paced. Each cadence has only two post-idle samples per variant; all maxima remain.
Reference p90 is worse in the refined comparison: small graph +11.2%/+7.3%, full
+5.4%/+5.3%. Neither candidate is selected as a broad winner. Restored worker tree
exactly to `6a06b1d`; both candidate commits and receipts remain recoverable.
Docs/serial-recovery-handles.md contains complete tables, source-stage allocation/
CPU evidence, known failures and repeat commands. No new Glider timing, Linux
rerun, remote qualification, publication, configuration or service change.

### 2026-10-22 — resumed bounded buffer screens

Committed preserved serial evidence/restoration as `77304a7`; resumed repo.check
passed. One-shot hashing (`8a43cb2`) and request-local buffer reuse (`e9c5ab3`)
passed worker/security/incremental/transaction qualification, but both failed
narrow performance screens. Reuse ownership proof passed nine retained-text cases.
24 fresh processes (16 ordinary, eight diagnostic) passed 960 steady and 96
post-idle semantic checks. Hash full steady p90 ratios were 1.285–1.352; reuse
outline/definition/reference p90 ratios 1.136/1.064/1.161 despite halving recovery
allocation. No larger MCP/Glider matrix was justified. Restored runtime exactly
to `6a06b1d`; candidate commits and raw receipts remain. No subagents, remote
operations or configuration changes. See `docs/recovery-buffer-screen.md`.

### 2026-10-22 — cooperative recovery resumed qualification

Preserved the rejected semantic-model reuse source/patch/raw receipts, restored
worker source exactly to performance candidate 94eb420, and retained the linked
investigate/rc2-warm-refresh branch. The instruction-only hook was verified on a
real Sol/medium bounded read-only review. Main js/dev and unrelated edits remain.

Actual semaphore-handoff EOF shutdown and ordinary five-second foreground
fallback during suspended maintenance pass. Idle accounting now proves successful
full sweeps and exact bytes, not merely attempts. Twelve repeated idle windows pass;
nine sweeps average 203.437 ms process CPU and 57.642 MB allocations each.

Matched MCP comparison completed 36 fresh processes and 5,904 measured semantic
checks across two graph sizes/cadences and three balanced product positions.
All raw sessions and maxima remain. This is local qualification, not an overall
performance win: definition latency and idle costs remain acceptance concerns.
The initial missing-PyYAML preflight and symlink-alias idle rejection are retained.
See docs/background-recovery.md for complete tables, receipts and limitations.
No new runtime optimization, publication, merge, deployment or platform claim.

### 2026-10-22 — definition/search and idle allocation screens

Two new serial matched direct-worker screens against 94eb420 pass functional gates
but are rejected on latency: background-only buffer reuse cuts idle allocations from
57.642 to 33.194 MB/sweep descriptively, with reference p90 +22.6%; bounded two-project
Roslyn search improves full-graph search p90 17.0%, with definition p90 +13.5%.
All source, patches, raw sessions and rejection decisions are retained. Runtime
worker files are restored exactly to 94eb420; main js/dev is untouched.

The corrected five-second warmup attribution probe passes 200 checked post-warmup
responses. Earlier timer/window mistakes have retained validity notes. Search passes
104 oracle comparisons plus two-task cancellation/drain/error-order probes. Buffer
ownership (nine cases), actual handoff/fallback and eight idle windows pass; six sweeps
verify exact byte accounting, averaging 199.817 ms CPU and 33.194 MB allocations.
Existing worker/security/mutation/incremental/background/transaction gates pass in
both screens. No new overall win or competitor matrix is claimed. Allocation-stack,
transport/wakeup, Glider idle costs and real/cross-platform qualification remain open.
See docs/background-recovery.md for tables, receipts and replay. No publication.

### 2026-10-22 — allocation stacks and definition boundary diagnostics

Two isolated EventPipe traces verify six successful full sweeps (5,845 files and
23,941,120 bytes each), zero lost events, and 3,227 managed-stack samples. Sampled
byte attribution is 50.68% compiler path/attribute validation and 37.63% MemoryStream
growth; measured allocation averages 57.606 MB/sweep. Exact per-type counts are not
claimed. Raw traces, collector package lock/notices, generated source and hashes remain.

Twelve matched direct/MCP diagnostic processes pass 960 ID-joined responses, including
480 exact definitions. Burst direct/MCP medians are 0.062/0.140 ms; paced medians
1.197/1.791 ms. Worker invocation and outer boundary both increase with pacing;
gate median remains <=0.0005 ms. Position-stratified results and all sessions remain.
Native protocol/process and generated worker/trusted suites pass. Two diagnostic
setup/logging failures are preserved and excluded. Production C++/Roslyn files remain
exactly 94eb420, with no application dependency/trust/default changes or publication.
See docs/allocation-definition-costs.md for limits, receipts, replay and next steps.

### 2026-10-22 — lexical path-string reuse screen

A graph-bound lexical-only parent-string candidate preserves fresh component/leaf
attribute checks and recovery. Twelve focused fresh-check/order equivalence cases,
existing semantic/security/incremental/rollback gates, actual handoff/fallback and
all twelve operation oracles pass. All-operation timing includes 960 exact measured
responses; four-operation timing adds 640 ordinary and 320 diagnostic responses.

Idle accounting proves six successful full sweeps across eight windows: 41.480 MB
allocation and 197.230 ms CPU per sweep. Allocation is descriptively 28.0% below the
prior 94eb420 run, but latency is mixed/unfavorable (full all-operation definition
p90 +8.7%, signature help +14.9%). Candidate is rejected, archived with source/patch/
raw receipts, and production source restored exactly to 94eb420. No larger competitor
matrix or overall-win claim. See docs/path-string-screen.md. No publication.

### 2026-10-22 — fresh native attribute candidate remains unaccepted

A macOS getattrlist reparse-flag reader retains fresh component validation and original
fallback. Thirty equivalence/fault/fallback cases pass; 2,000 warmed reads allocate
zero measured managed bytes versus 480,000 for the original reader. One race-probe
assertion error is preserved and corrected without changing production candidate code.
Worker/security/trusted/incremental/background/rollback gates and actual handoff/fallback
pass. Six verified idle sweeps average 46.888 MB allocations and184.375 ms CPU; this
is a separate-run descriptive improvement, not matched statistical idle qualification.

Four-operation and all-twelve-operation screens retain all adverse tails. A fixed-phase,
position/predecessor-balanced confirmation adds4,608 exact responses across8 actual
processes; symbols/references p90 remain about6% unfavorable. A duplicate-output-row
bookkeeping bug is preserved, independently validated/corrected in separate derived
files, and fixed for future runs; no timed requests or outliers were dropped.
Production is restored exactly to94eb420. Candidate source/patch/raw receipts remain
under perf-preservation and native-attributes-screen-v1. No overall-win claim or
larger competitor matrix. See docs/native-attribute-screen.md. No publication.

### 2026-10-22 — native attribute noise control and matched follow-up

Eight identical-binary balanced processes pass4,608 exact all-operation responses;
independent audit confirms identical commands, unique slots and balanced positions/
predecessors. Tail variation differs by operation and does not erase adverse cells.
Nine matched real MCP processes compare94eb420/native/Glider13.3.0 on the paced
5,845-file graph, passing1,440 steady and3,220 total responses. Native references
median is9.7% slower than94; search p90 is2.5% slower. Definition/search medians remain
64.4%/5.4% slower than Glider. Every sample, adapter and position stratum is retained.

Matched idle sources alternate order across eight serial processes and sixteen windows.
Each source verifies six successful full sweeps with exact byte/publication accounting
and no failures/aborts. Native managed allocation falls57.643→46.889 MB/sweep and CPU
206.820→189.148 ms/sweep; GC pause increases2.975→3.508 ms/sweep. Short synthetic
macOS evidence does not qualify native allocation, Glider idle or real/cross-platform
behavior. Native candidate remains unaccepted; production runtime is byte-identical
to94eb420 on investigate/rc2-warm-refresh. No commit or publication. See
docs/native-attribute-screen.md for all receipts, limitations and replay. Next isolate
reference median and definition/search boundary costs before another allocation design.

### 2026-10-22 — reference and response-boundary isolation

Extended generated diagnostics pass 1,280 joined responses across eight serial
processes; a same-search-payload control adds 640 across four processes. Protocol/
process tests 2/2 and generated semantic/security/trusted suites pass in each probe.
Independent audits verify exact IDs, balanced positions/predecessors, semantic and
replay identities. All 960 measured definition/reference requests read exactly one
fresh 4,096-byte target; production validation/recovery is unchanged.

Paced MCP medians: definition 0.470 ms (refresh 0.117, outside invocation 0.277);
references 1.437 ms (FindReferences 0.823); search 23.143 ms (declarations 9.038,
outside invocation 12.562). Same-payload replay still costs 9.629 ms end-to-end,
including 7.788 ms core thread CPU, while worker invocation is 0.0009 ms. Core JSON
parsing/envelope/serialization work is material. Nested scopes are not additive.
These are instrumented synthetic diagnostics, not ordinary/Glider performance wins.
Prior native reference session ratios 0.945/1.133/0.945 also show aggregate instability;
all adverse results remain and the native source stays unaccepted.

Runtime remains byte-identical to 94eb 420 in the preserved worktree; no publication.
Receipts, source, raw sessions, per-position/per-session metrics and replay are in
docs/reference-boundary-costs.md. Next screen a narrowly scoped JSON ownership/copy
change while retaining dual content and all parser/security/cancellation contracts.

### 2026-10-22 — JSON ownership screen remains unaccepted

A move-only C++ response candidate preserves text/structured content, parser depth/
size/ID checks, cancellation locking, errors and unchanged exact 94 workers/recovery.
Both frozen cores pass native protocol/process gates and 24 current protocol tests,
including 24 modern/legacy payload subcases. One legacy-handshake test-setup rejection
against unchanged 94 is retained separately; corrected tests pass before all timing.

All-twelve MCP screening passes 4,608 measured checks across both graphs. Full search
median/p 90 improve 12.9%/10.7%, while full reference p 90 worsens 16.1% and small type-
hierarchy p 90 worsens 22.0%. A separate repeated paced full-graph screen passes 1,536
checks but definition/reference medians worsen 20.7%/28.9%, with search effectively
unchanged. A generated same-payload control passes 192 checks and records 17.5% lower
core thread CPU. This diagnostic benefit does not establish an ordinary overall win.
All sessions/adverse cells/position strata remain; no larger Glider matrix is run.

Candidate source/patch/decision is archived before restoring only its two runtime
files to 94eb 420. The dual-content protocol test and reproducible workflows remain.
No publication; main js/dev and unrelated changes are untouched. See
[JSON response copies](json-response-copies.md) for raw receipts, qualification limits,
replay and the predefined-control next step. Native allocation, Glider idle and
real/cross-platform qualification remain open.

### 2026-10-22 — lower core CPU versus paced latency controls

Eight interleaved source/A/A processes pass 1,024 measured +1,024 acclimation exact
responses with predefined within-process round/equal-gap blocks, measured actual gaps,
verification costs and correlated client/core/worker IDs. All 1,364 warmup and 32
initial oracles remain. All 768 targeted measured queries read one fresh 4,096-byte
file; no foreground full recovery occurs. Same-binary label variation remains.
Round search mean decomposition: outside invocation -1.536 ms, worker invocation
+2.056 ms, total +0.521 ms. Equalizing gaps does not universally rescue worker cost.

A narrower four-process generated worker-CPU follow-up passes 512 measured +512
acclimation, 680 warmup and 16 initial oracles, plus native-clock ABI/calibration and
worker semantic/security/trusted gates. Equal-gap search worker wall/CPU ratios are
1.393/1.413 while core CPU is 0.813; round search instead has essentially unchanged
worker costs and client ratio 0.952. Worker process CPU includes parallel runtime/GC
work and is not an off-CPU measure. Frequency/cache/scheduler causes are unmeasured.
No adverse cells, acclimation records or outliers are removed; mean and nonlinear
session-median estimates both remain. No accepted runtime or causal hardware claim.

All production runtime remains exact `94eb420`; copy candidate stays archived/unaccepted.
No publication, main checkout change or extra agents. See
[copy pacing context](copy-pacing-context.md) for all receipts, counts, plans, limits,
independent audits and replay. Next ordinary comparisons need actual-gap controls and
stable session/position evidence before another response design or acceptance.

### 2026-10-23 — ordinary matched gaps and session/position evidence

Sixteen predefined serial ordinary processes pass 3,072 measured +3,084 warmup +64
initial oracle =6,220 exact semantic/dual-content responses. Four source pairs and
four identical-binary sham pairs use the same frozen worker/configuration and balanced
positions/predecessors. Actual gaps, verification and round sleeps remain; no timing
filters, replacements, instrumentation or performance-driven exclusions are applied.

Source session median/p90 ratios: symbols 1.093/1.030, definition 1.117/1.043,
references 1.263/0.963, search 1.015/0.996. Symbols/references are slower in all four
chronological pairs; search directions vary. References improve at position zero but
worsen at positions two/three in every pair. Same-binary variation and all adverse
cells remain. Medians across position mixtures are nonlinear; aggregate p90 gains
do not establish a reproducible overall win. No cause is attributed to CPU/frequency.

Production stays exact `94eb420`; archived copy candidate remains unaccepted. No new
Glider matrix, source change or publication. See [ordinary matched evidence](ordinary-matched-gaps.md)
for raw receipts, every pair/position, actual gaps, replay and limits. Next isolate
baseline reference position/predecessor sensitivity with a narrow predefined control
before another response design; Glider idle/native allocation/real-platform gaps remain.

### 2026-10-23 — baseline reference history and fixed-cadence wait placement

A Sol/high design review precedes four serial ordinary baseline94 processes with
full 24-order blocks and adjacent matched pacing pairs. All 3,072 measured +512
acclimation +752 warmup +16 oracle responses pass. Position/predecessor associations
repeat but interact: after-search references are faster at position 1 under round
pacing, while slower at position 3. Gap-floor pacing changes achieved rate, so this
descriptive result cannot isolate idle time or a runtime/hardware cause.

Astra/high reviews the causal limits and proposes one executed fixed-cycle control.
Four new serial baseline processes hold 250 ms cycle targets, symbols/definition/search
slots, query order and predecessor fixed while relocating 25 ms waiting across refs.
All 2,048 measured +512 acclimation +384 warmup +16 oracle responses pass. References
median rises 2.523→3.930ms (ratio 1.558), worse in all 4 sessions/all 16 nested block pairs;
p90 ratio 1.502. Actual cycle medians stay 250 ms, with 0 fixed-slot readiness overruns.
Actual timer wake lateness is retained; no claim of perfectly equal realized starts.
Request rate alone is insufficient in this fixed context, without locating the
mechanism or transferring prior instrumented worker-CPU localization.

Combined 7,312 exact semantic/dual-content responses; all raw phases, gaps, periods,
paired blocks and adverse cells remain. No runtime change:28 production files exact94,
validation/security/recovery preserved; copy candidate still archived/unaccepted.
No publication or new Glider matrix. See [reference context](reference-position-context.md).
Next localize the fixed-schedule extra reference cost with a separate narrow stage/CPU
probe before any source remedy; Glider idle/native allocation/real-platform gaps remain.

### 2026-10-23 — fixed-schedule reference stage and boundary attribution

Four serial baseline processes (ordinary/probe/probe/ordinary), balanced incoming
wait orders and unchanged 250 ms cycles, pass 2,048 measured +512 acclimation +384 warmup
+16 initial oracle =2,960 exact semantic/dual-content responses. Sol/high scope review
finishes before timing. Existing generated observers/qualifications are reused by
hash; no new runtime build. Fresh ordinary/probe reference mean/median penalties
are positive in all 4 processes/all 16 nested pairs; median ratios 1.581/1.524. No fixed-slot
readiness overruns; wake lateness and all actual periods remain.

Probe wait-minus-immediate mean partitions: refresh/admission +0.2004/+0.2014ms,
measured semantic stages +0.4833/+0.5758ms, invocation residual +0.0554/+0.0661ms,
boundary +0.4977/+0.6185ms, totaling +1.2367/+1.4618ms. FindReferences adds
+0.4083/+0.4989ms; process invocation CPU increases but is parallel/background/GC
inclusive, not foreground/instructions/offCPU. Separate receipt-only boundary
algebra identifies increments around worker envelope, core routing and outer MCP/
client; none is pure transport. No nested timer double counting or median subtraction.

All 1,104 recorded targeted probe queries read 1×4,096 bytes; 368 searches read 0. No
foreground full recoveries; background sweep accounting is not inferred. All
phases/IDjoins/adversecells/meanidentities remain. Validation/security/recovery and
28 production files stay exact94; archived copy candidate remains unaccepted. See
[fixed-schedule attribution](reference-fixed-attribution.md) for receipts/replay/limits.
Next distinguish work growth from execution/runtime-state effects in FindReferences
and core routing before any remedy. No publication or Glider matrix.

### 2026-10-23 — short work-counter qualification fails before FreeFlight timing

Astra/high reviews a bounded process-instruction probe before collection. Public
proc_pid_rusage own-process access works; initial native loop doubling passes
(1.984/2.000/1.996), without profiling/settings/trust changes. xctrace is unavailable
in the installed developer tools. Stronger exact-helper managed direct/async/joined
calibration fails declared scaling bands; no FreeFlight probe is built or timed.
All 90 work +500 empty +20 nested +1 ABI observations remain, including joined ratios
4.441/1.438/3.023. This is not proof of broken counters or target instruction growth.

A separately reviewed native-only small-complement calibration retains 224 nested
and 2,000 empty observations. Scaling passes, but one routing-sized repeat range is
6.6099%, above the declared 5% limit; resolution floor 39,524 instructions. It also stops
before generated FreeFlight source/build/timing. No thresholds relaxed, samples
removed, repeated failed calibration or benchmark matrix follows. A no-query audit
recomputes both failure decisions; audit success does not convert qualification
failures into passes. Draft post-gate build paths remain unexecuted/unqualified.

Work-versus-runtime distinction remains unresolved for FindReferences/core routing;
prior wall/CPU attribution remains within its existing limits. All 28 production files
remain exact94 with fresh validation/security/recovery intact; prior local work and
receipts remain, main unchanged, copy candidate unaccepted. See
[qualification failures and receipts](reference-work-qualification.md). Next validate
a suitable short-concurrent-work measurement path or separately define a defensible
lower-precision question before another run. No publication/commit/Glider matrix.


### 2026-10-23 — whole-block external work counters also fail qualification

A separate bounded Astra/high review defines whole-process four-second work totals,
without stage attribution. Two diagnosed setup errors (clock origins, then unequal
CPU windows) remain in aggregate-work-calibration-v1/v2. Corrected v3 uses one clock
domain, separate bracketed cumulative CPU checks and fixed complete-path warmup.
Two fresh managed children retain all32windows/512measuredcycles and deterministic
joined-task checksums. Structural and CPU-unit checks pass; all12paired composite
instruction gates fail: doubling ratios1.115–2.131, predicted80M±5% increments instead
19.44M–104.23M. No outliers removed or scaling gates relaxed; no unchanged retry.
Empirical uncertainty195.82M includes whole-process scaffolding/runtime work and is
not a hardware-resolution claim. Receipt-only audit reproduces the failure.

Zero new FreeFlight queries/probe builds; no target matrix or optimization accepted.
All28 production files remain exact94 on investigate/rc2-warm-refresh at94eb420;
main js/dev unchanged and earlier local work/receipts preserved. Prior correctness
results are preserved, not freshly rerun. FindReferences/core-routing work-versus-
runtime attribution stays unresolved. Next use bounded structural review and the
existing all-operation wall/CPU screens before another remedy. See
[qualification evidence](reference-work-qualification.md#separate-whole-block-external-counter-qualification--2026-10-23).
No commit, push, merge, publication, deployment or Glider matrix.


### 2026-10-23 — structural worker-frame reader candidate screened and unaccepted

Review finds repeated worker-response prefix scans and a full-frame substr copy.
A generated-only incremental newline scan plus iterator-range JSON parse changes
only Process::request; no worker/model/cache/validation/recovery/default change.
Both frozen cores pass native protocol/process2/2 and current protocol24tests,
including new coalesced-tail, fragmented Unicode and exact/over8MiB response tests.
Unchanged exact94 worker qualifications are reused by identity, not freshly rerun.

Matched ABBA screens cover all12operations on433/5845files:8serial processes and
2304exact measured responses, both content forms, balanced positions/predecessors.
Frozen any-cell ratio>1.10 stop gate triggers: full-graph references p90+56.3%, small
callHierarchy p90+15.0%; full-graph search median improves1.9%. One candidate session
concentrates the reference tail; both remain, with no causal/noise excuse. Receipt-only
audit recomputes all ratios and rejection. No unchanged retry or larger matrix follows.
Candidate source/binaries/diff/logs/receipts remain archived under response-copies/
worker-frame-view-v1. All28 production files stay exact94 in the preserved worktree;
main and earlier work remain. See [structural review and every operation result](reference-structural-review.md).
Next review immutable worker request ownership/dispatch without weakening independent
cancellation, gate handoff or shutdown. Glider/idle/real-repository gaps remain.
No commit, push, merge, publication or deployment.

2026-10-23: [Performance checkpoint and remote-execution handoff](performance-handoff.md) records the requested js/dev consolidation, ignored receipt transfer requirements, unaccepted experiments and next A/A controls. Existing qualification limits remain.


### 2026-10-23 — compact Git evidence replaces blanket build-tree transfer

Supersedes the18GB handoff requirement. Git retains a bounded evidence checkpoint
(10MiB maximum;1MiB compressed-object maximum), original hashes/paths, complete-file
JSON/JSONL samples including failures, and small source reconstruction patches.
Builds/caches/SDKs/copied sources/generated fixtures stay ignored and rebuildable.
Capture discovers1026JSON/JSONL files, deduplicates647objects, stores514in Git and
catalogs133external objects (~108MiB compressed) for optional historical analysis/R2.
External original measurements are not rebuildable and are not silently counted as
Git-retained evidence. Bulk diagnostic logs/traces are explicitly outside this export.
No original files were deleted or uploaded.

`benchmark.evidence.check` validates hashes/budgets without old build trees and
reconstructs all6preserved rejected source candidates from exact94 plus tiny patches.
Contract tests cover lossless deduplication, relocation, overflow, tampering, traversal,
size limits and symlink/private-key exclusion. These are archival/source checks, not
new benchmark/runtime passes. See [small benchmark assets](../benchmarks/README.md)
and [updated handoff](performance-handoff.md). Unrelated local edits remain untouched.

## 2026-11-17: Local NU1510 trusted-loader repair

At installed source revision 39c3cc83, project-bound NU1510 Warning records were
flattened into Roslyn Failure diagnostics and rejected. Added only NU1510 to the
existing exact-message, project-bound warning recovery allowlist. Warnings remain
visible with degraded fidelity; actual MSBuild errors still reject loading.

The restored fixture reproduced this failure before the repair. Safe-source and
trusted suites passed after it, including NU1510 Error records and warnings
promoted to MSBuild errors. The same suites passed with the installed bundle's
unchanged self-contained runtime. Built with installed SDK 11.0.100; the temporary
test checkout SDK override was restored afterward. Native build/test commands were
used because the pinned preview SDK is not installed. No dependencies were changed.

Installed only the worker assembly and symbols, retaining original files and a
patch under the operator's local share directory. Reopened the application project
through the live MCP endpoint: five projects and 3,903 files loaded. Freeflight
resolved the requested mutation method and its outgoing service-interface call.
The full solution still rejects its documentation project for missing references;
that separate check was not weakened. No consumer source, Git commit or push.

## 2026-11-19 Go navigation

Added one optional gopls worker behind the existing FreeFlight MCP and
startup-only trusted-root policy. The worker translates supported LSP operations
and returns bounded in-workspace locations. It leaves Go project semantics with
gopls and uses the existing process lifetime, cancellation and recovery policy.

On Linux x86-64, `core.build` and `core.test` passed with a local CMake 3.31.6 and
the repository's hash-verified JSON 3.12.0 archive. `integration.go` passed the
small fixture and five exact DockPipe MCP answers with gopls 0.23.0, Go 1.26.10
and Node 24.11.1. DockPipe source and Go manifests checked by the suite retained
their hashes. The fixed tool and offline same-model benchmarks, along with the follow-up
language assessment, are in [Go navigation and the next language](go-navigation.md).

## 2026-11-19: Navigation performance and additional engines

Retained a bounded Go open-document set so gopls can reuse typed packages,
with fresh bounded reads for every open overlay. Added module preflight to
report invalid or unsupported project metadata before gopls starts. Added
exact symbol output, workspace-relative scope and opt-in one-based citations.
Six paired DockPipe sessions per arm verified all five exact answers. Warm
five-task latency fell from 495 to 33.4 ms. The first pass rose from 1,068 to
1,181 ms. Exact/scoped citation payloads used 151 tokens compared with 610 for
the original output. The offline Codex CLI comparison used Qwen3-4B with
read-only tools in a loopback-only namespace.

Added optional Pyright 1.1.414, clangd 20.1.8 and PipeLang workers using the
same stdio transport and startup workspace trust. `integration.lsp` passed
seven tests including real FreeFlight Python packaging helpers, the FreeFlight
C++ core with an operator-prepared compilation database, and the DockPipe
PipeLang workflow's six cross-module references. `integration.go` passed all
four tests. `core.test`, the 34 TypeScript/JavaScript worker tests, the Roslyn
safe-source suite with the prebuilt worker, and the C#/TS MCP integration
passed on Linux. Node-to-Node stdio checks used an isolated namespace with
local socketpairs available. See the [worker guide](../workers/lsp/README.md)
and [benchmark report](go-navigation.md).

### Staging promotion audit repair

The November 19 promotion run failed the locked MCP client dependency audit.
Refreshed four transitive entries within the existing official SDK dependency
ranges. The official client MCP checks passed and npm reported zero findings in
the client, site tooling and TypeScript production graphs.

Pinned the upstream nginx 1.31.7 Alpine image and exact signed Alpine package
updates for the serving container. A local Linux x86-64 image built from the
serving Dockerfile passed health, asset byte and staging robots header checks
as UID 101 with a read-only root filesystem. Trivy 0.76.0 found zero high or
critical vulnerabilities in that saved test image. Hosted CI qualifies both
actual Qt/Wasm site images separately.

## 2026-11-29 C++ header definition lookup

On Pop!_OS 22.04 x86-64 with clangd 20.1.8, the PipeLang JSON adapter
definition queries returned `lsp_index_failed`. Raw clangd returned empty
definitions and reported missing `<cstddef>` with both the original and cached
compilation databases. The six compile records were identical. A verbose
`clangd --check` showed valid project include flags and the same GCC 12
selection for the inferred header command and the including source's direct
command. The host's C++ standard headers belonged to GCC 11.

An operator-supplied navigation database with
`--gcc-install-dir=/usr/lib/gcc/x86_64-linux-gnu/11` restored both definitions
in raw clangd and FreeFlight. The returned implementation locations were
`DocumentWriter.cpp:307` and `Reader.cpp:699`. The FreeFlight worker also
returned both adapter symbols and their source references and rejected an
out-of-workspace definition request. Compiler probing remained disabled.
FreeFlight's missing-header error now points to system include paths and
toolchain selection alongside project include paths.

The `integration.lsp` C++ fixture tests an exact definition from a header
omitted from the database. The including translation unit supplies a
relative include path, and the fixture also checks workspace symbols,
header and source references, and rejection of external files and scopes.
Both C++ tests and the startup trust check passed through the prebuilt local
core. In the run with all backends configured, Pyright and PipeLang exited
during initialization. `core.build` was blocked by host CMake 3.22.1
because the repository requires 3.25 or later.

## 2026-11-29 Dependabot consolidation and site CI

FreeFlight PR #58 includes the pinned CodeQL, setup-python, and setup-dotnet
action updates from #49, #50, and #51. It also includes the Roslyn 5.12.0,
Microsoft.Build.Framework 18.7.1, StringTools 18.12.2, and cryptography 11.0.0
updates from #52, #53, and #55 with one regenerated NuGet lockfile. Locked
build, safe-source and trusted-project tests, and dependency audit passed on
Linux x86-64 with the repository's pinned .NET 11 RC2 SDK. The audit found
zero NuGet or npm vulnerabilities in the checked graphs.

The TypeScript 7.0.2 update from #6 still fails 28 of 34 worker tests on
Linux x86-64. The worker uses the classic JavaScript Language Service API,
including `ts.sys`. The consolidation retains TypeScript 6.0.3.

Both hosted Qt WebAssembly site jobs failed at `apk add` because the
Alpine 3.24 index no longer offered libexpat 2.10.0-r0. The existing
digest-pinned nginx image built with the signed libexpat 2.11.0-r0.
The next hosted runs reached the image audit and each environment reported
seven high findings against the base image's libxml2. Pinning the signed
libxml2 2.13.9-r5 fixed all seven ranges. The rebuilt Linux x86-64 image
with an HTML fixture passed nginx validation under UID 101 and the pinned
Trivy 0.76.0 high and critical scan with zero findings. Hosted Qt WebAssembly
and platform qualification remain pending.

## 2026-11-29 Site redesign conflict resolution

Reconciled the site redesign review branch with `dev`, preserving both sets
of acceptance and task-log entries. The site tests now apply the
competitor-copy assertion to the landing renderer and HTML fallback. The
allowlisted guides retain exact source and hash checks, including links to
the repository's public comparison evidence.

On Linux x86-64 the three source-document cases passed. The reader built
from its locked browser dependencies and included the seven source guides
and renderer notices. The dependency audit found one low-severity DOMPurify
advisory group and zero high or critical findings. Full Qt WebAssembly and
browser smoke tests were not rerun locally for this conflict resolution.

## 2026-11-29 Integration pull request routing

PR #41 skipped native and site qualification because the promotion check
classified its feature branch as a Dependabot exception and rejected the
27-file diff. Dependabot version updates already target `dev` for Actions, npm,
and NuGet on the default branch.

The promotion check now validates source branches only for staging and
production. Local tests cover `dev` requests from feature, shared development,
Dependabot, and fork branches, plus same-repository promotion requirements for
staging and production. The revised check also passed with PR #41's GitHub
payload. GitHub rulesets, CI job requirements, and release artifact provenance
retain their existing configuration.

## 2026-11-29 Site and release review fixes

The HTML fallback restores its visible theme selection from validated storage.
Qt uses the WebAssembly platform's notifying color-scheme property in System
mode, and focused primary controls show a white outline. The standalone site
rebuild guide lists Node.js and npm. A local pinned-Chromium check exercised
fallback restoration, system changes, explicit overrides, and invalid stored
values. The hosted browser smoke test now checks live Qt palette changes.

Release qualification selects matching successful CI and CodeQL push runs on
`dev`. Staging and production still require same-repository promotion PRs,
commit ancestry, identical trees and verified artifacts. The local
`release.policy` workflow passed all 91 fixture tests, including selection of
the exact qualifying `dev` run. No hosted release or deployment was exercised.

## 2026-12-05 Installed LSP startup

The Linux x86-64 installed preview with Node 24.22.0 reproduced the
startup failure after successful workspace discovery and open. Pyright
exited with code 1 and PipeLang with code 0. Neither exit had a signal
or produced stderr in a bounded 4 KiB capture. Under command isolation,
`getsockname(0)` returned EPERM on Node's socket-backed stdio while
reads from the descriptor succeeded. Both backends advertised navigation
capabilities over anonymous pipes in the same sandbox.

The native package now includes the adapter and its Linux stdio fallback.
The installed-bundle handshake regression failed with the old worker and
passed with the fixed worker. It also passed after MCPB extraction to a
Unicode path. The configured backends passed exact symbol, definition and
reference checks on real Python and PipeLang files. The PipeLang workspace
copy included its compiler SDK imports under the authorized source root.
A complete new native release build and other platforms remain unverified.

## 2026-12-06 Advisory CI scope report

The PR workflow reports matching prior qualification without emitting a skip
decision. Static bootstrap, native qualification and site jobs match their
definitions on `dev` and depend only on promotion policy. The previous PR head
failed that structural comparison. All 24 `development.test` cases passed
locally, including the regression for the qualification job dependencies.

The review follow-up moved the workflow structure check to `repo.check`,
which already uses PyYAML. `development.test` passed all 23 remaining tests
with Python's site packages disabled.

## 2026-12-12 Managed session navigation

The capability probe reproduced both failures. Opening the configured
Go cache's `home/go/telemetry/mode` for writing returned EROFS. The Linux
worker now reuses a private temporary cache on EROFS or EACCES. Pyright
exited 1 with no signal or stderr. Socket name lookup returned EPERM and
Node exposed generic Readable/Writable streams. Installed the existing
descriptor adapter for Python and exit reporting alongside the Go change.
The staging core and trusted roots were unchanged. The same probe and live
semantic queries passed inside workspace-write in a fresh managed session.
Regression cases cover read-only cache navigation, fallback symlink refusal
and Python exit status without child stderr.

## 2026-12-12 Staging publication recovery

Staging run 49055483912 stopped before publication. PR #82 shared a merge
event with #81, whose head was the actual second parent. The collector now
checks actual merge event IDs against the qualification-to-release ancestry
path before validating parent identities. The recovery branch starts from
staging to include the missing history in dev. Local Linux validation passed
all 93 release.policy tests with umask 022. The default group-writable umask
had failed the static delivery fixture. The recorded #82 merge failed the
expected check, and a subsequent simulated promotion passed.

## 2026-12-13

- Traced the Desktop stdio probe and reproduced the discovery failure on the
  previous installation. Added the [MCP caching hints](https://modelcontextprotocol.io/specification/2026-07-28/server/utilities/caching)
  for modern discovery and listing. Preserved the legacy handshake, tool call
  envelopes, startup authorization and worker configuration.
- Verified the modern regression failed before the change. DockPipe
  `repo.check`, `lint`, `core.build`, `core.test` and `integration.test` passed on Linux x86-64
  (24 protocol tests and the process suite). Covered both supported legacy
  revisions, fallback negotiation, capability advertisement, listing and calls.
- Replaced only the local executable with rollback retained. Verified unchanged
  configuration hashes and real Desktop app-server calls as recorded in
  [acceptance](acceptance.md#mcp-discovery-compatibility-2026-12-13).

## 2026-12-15 — Consolidated Roslyn updates

Dependabot PRs #95–97 split exact MSBuild dependencies, producing NU1605
and NU1608 on all five runners. Aligned the five MSBuild family references
at 18.13.1 including Utilities.Core, updated Pkcs to 11.0.1 and regenerated
the lockfile. Kept runtime exclusions and warnings as errors. Grouped weekly
Actions, npm and NuGet updates into one version PR targeting dev.
See [local validation](acceptance.md#roslyn-dependency-alignment-2026-12-15).

## 2026-12-13 — Roslyn warm snapshot test

- Reproduced the [ARM64 qualification failure](https://github.com/Dockpipe-Industries/freeflight/actions/runs/49074272604/job/150954657173)
  locally by crossing the five-second snapshot lifetime between two queries.
  Reusing an indirect input leaves its original validation time intact.
- Moved the existing watcher overflow and full reread ahead of warm measurements.
  Kept exact byte and reuse assertions, checked the refreshed definition, and
  removed the fixed settling sleep. Worker behavior and limits are unchanged.
- On Linux x86-64, DockPipe `repo.check` and `workers.roslyn` passed with the
  pinned SDK, including safe-source and trusted project tests. The controlled
  timing comparison is in [acceptance](acceptance.md#roslyn-warm-snapshot-measurement-2026-12-13).

## 2026-12-15 — C++ compilation databases across worktrees

- Reproduced successful workspace activation followed by `lsp_backend_unavailable`
  on two managed checkouts. The pinned database described a separate checkout.
  The first worktree had no local database. Generating an external database
  alone did not change the pin. Direct selection worked with host-visible
  standard includes. System CMake 3.22.1 was too old for the server, so the
  existing staged CMake 3.31.6 was used for the successful build.
- Preserved explicit pins, added opt-in bounded local discovery and exact
  startup root/build pairs, and resolved aliases before source containment
  checks. No worktree-specific path mapping or persistent policy change.
- Verified through the rebuilt stdio MCP server and recorded the scope and
  limitations in [acceptance](acceptance.md#c-worktree-database-selection-2026-12-15).

## 2026-12-15 — Linked Git workspace authorization

- Started from draft #98 at `c4960ff`. Traced client stdio startup through
  immutable root policy, discovery, workspace activation and per-root worker
  startup. Reused the existing C++ database selection and worker commands.
- Added bounded Git registration discovery, reciprocal path validation and
  request-time cleanup. Documented the one-time [client setup](workspaces.md#linked-git-worktrees-in-codex-and-claude-code).
  The initial validation used a development build.
- Recorded [Linux checks and remaining platform gaps](acceptance.md#linked-git-worktrees-2026-12-15).

### Local activation

Installed the Linux development server and current Go and LSP adapters alongside
the prior version. Configured Codex and Claude Code to use the same operator
policy, retaining the previous trust list and main-checkout C++ mappings.
Verified both saved commands against live Git registrations and two revisions.
The installed server still uses the existing provisioned runtime and toolchains.

### Windows worktree fixtures

[Windows CI](https://github.com/Dockpipe-Industries/freeflight/actions/runs/49647375115/job/152910631331)
failed when two tests opened Git's hidden checkout marker for overwrite.
Update the existing file in place and truncate any remaining bytes. This keeps
the original file attributes and exercises the same invalid and relative pointers.
All six worktree tests passed locally on Linux with both navigation backends.

## 2026-12-15 — #101 linked project selection and compilation metadata

Continued #98 on its existing branch. Its Git registration checks covered
external checkout roots, but selecting a subproject required an exact match.
Relative document paths also hit the absolute-root error. Keep the selected
project separate from the checkout used to revalidate Git membership. Resolve
documents relative to the selected project before canonical authorization.

The original global clangd database could describe another tree. The initial
auto mode searched fixed layouts and discarded commands with foreign source
paths or missing host working directories. The affected package checkout had
no local database during this investigation. Use bounded project discovery,
disjoint database composition, main-to-linked translation backed by the core
and operator-provided container mounts. Preserve explicit pins, isolate caches
and report partial command coverage. No client configuration or installation
was changed. See the [acceptance evidence](acceptance.md#multi-repository-navigation-follow-up-2026-12-15-101).

## 2026-12-15 — PR #98 review follow-up

Prioritized explicitly configured Git repositories before broad folder scans
under the existing shared entry limit. Workspace listing, opening and C++
checkout identification use the same discovery inputs. Filter inherited
repository-location variables for each fixture Git subprocess. Added failing
then passing regressions for both review findings and documented the remaining
budget limit in docs/workspaces.md. See docs/acceptance.md for Linux evidence.

## 2026-12-18 — Linked checkout activation

Reproduced the discrepancy between discovery and capabilities on a single
stdio server. Corrected MCP tool descriptions and shared workspace.open's
registration lookup with inactive-root diagnostics. A match only changes
the error guidance. Explicit open still owns activation, and active requests
still check live membership. See [acceptance evidence](acceptance.md#linked-checkout-activation-2026-12-18).

Moved the activation regression from Python to a native MCP client test.
The new test exercises the built server in a separate process with a bounded
CTest timeout. Existing real Git coverage remains unchanged.

Reconciled both logs with dev at 3986e39, retaining the activation and
discovery evidence. The merged Linux build passed all five CTest suites.

## 2026-12-18 — Automatic C++ and PipeLang project discovery

Shared bounded checkout traversal between the language adapters. Preserved
explicit project selection and existing build database precedence. Added
inferred clangd commands, automatic PipeLang entry selection, and optional
operator-owned SDK inputs. Reproduced a Linux GCC header mismatch and verified
navigation after matching the system compiler symlink. The older installed
PipeLang compiler rejected the real fixture. Rebuilt the pinned compiler in
an isolated generated directory and verified cross-file navigation with its
libraries. See [acceptance evidence](acceptance.md#automatic-c-and-pipelang-discovery-2026-12-18).

## 2026-12-18 — Compile project discovery from PipeLang

Replaced the new Node discovery modules with a compiled PipeLang policy for
entry selection, source grouping, database precedence and command construction.
The C++ host enumerates authorized paths, handles limits and temporary files,
and passes compiler inputs to the existing LSP adapter. Restored the original
Python suites and added PipeLang assertions under CTest. The machine-wide
C++ discovery setting preserves legacy database-only behavior for plain auto.
See [native discovery evidence](acceptance.md#native-discovery-revision-2026-12-18).

## 2026-12-18 — Keep SDK resolution in the native compiler

Restored the LSP adapter from dev. The native editor compiler resolves missing
imports from the pinned libraries without accepting SDK paths or exposing
library locations as project results. The policy build helper now reads and
writes fixed names in each target's build directory, removing the command-line
file paths flagged by CodeQL. See [validation](acceptance.md#unchanged-lsp-adapter-2026-12-18).

### 2026-12-21 — TypeScript 7 compiler migration (#117)

Reproduced the missing classic API on 7.1.2. Routed project discovery and
diagnostics through the synchronous native API with bounded callbacks. Kept
6.0.3 under the editor alias for operations listed in the worker migration notes.
Updated staging and host-specific packaging, including compiler and editor notices.
The worker suite passed 36/36 on Linux x64. The MCP integration and resource
recovery tests passed using existing local core and Roslyn binaries with .NET 11.
This run did not rebuild Roslyn against the PR lockfile. Removing the editor alias
still requires equivalent bounded TypeScript 7 editor APIs and fixture coverage.

The Ubuntu 22.04 compatibility check now requires the compiler ELF and accepts
empty ABI requirements only for its exact path with static executable evidence.
Dynamic binaries retain the existing version checks. All eight offline policy
tests passed. Hosted clean Ubuntu and Fedora container reruns remain pending.
