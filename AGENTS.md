# FreeFlight contributor and agent guide

Machine-readable router: `docs/agents/index.yaml` (schema 1). Open tasks:
`docs/agents/task-index.yaml` (schema 2). Start with the matching route before edits.
Scoped instructions exist in src/AGENTS.md, workers/AGENTS.md, workflows/AGENTS.md
and site/AGENTS.md. Canonical documentation remains in docs/README.md.

## Prerequisite gate

Pause implementation/builds until the agent router, scoped instructions and
bootstrap inspection pass repo.check. Validate links and latest amendment
consistency whenever guidance changes. Do not erase implementation already present.

## Readable code

Preserve blank lines between logical sections. Do not compress or remove spacing that aids readability.

## Task routing

| Work | Read first |
| --- | --- |
| Core protocol/processes | docs/agents/core/architecture.md, verification.md |
| Language engines | workers/AGENTS.md and the relevant worker README |
| DockPipe tasks | docs/agents/workflows/development.md, workflows/README.md |
| Security/dependencies | SECURITY.md, docs/agents/core/dependencies.md |
| Release/Registry/DockPipe integration | docs/agents/release/distribution.md |
| Site/public claims | docs/agents/site/product.md, source-of-truth rules |
| Guidance/tasks | docs/agents/README.md and task-index.yaml |

The native Registry amendment supersedes dedicated DockPipe store publication.
One standalone distribution; no duplicate FreeFlight-specific DockPipe package.
Keep general DockPipe changes in a separate scoped branch and draft PR. No security
settings, credential generation or persistent permission expansion without approval.
Use `dev` as the integration target for implementation and Dependabot version
updates. Pull requests into `dev` use regular review and CI from any source
branch. Promote `dev` to `staging` and `staging` to `master` through reviewed
pull requests with verified gates. Never push implementation directly to those
three branches. Protection settings require action-time approval. Verify their
remote enforcement independently.

FreeFlight is one C++23 MCP server with internal native language workers.
Use DockPipe workflows as the authoritative development interface. Keep native
CMake and worker manifests directly usable. Never duplicate task orchestration in
npm scripts or CI. Workflow layout follows DockPipe Cloud's inspected conventions.

Generated output belongs in bin/.local; DockPipe owns bin/.dockpipe. Never clean
untracked developer files indiscriminately. Keep source, credentials, telemetry and
private organization implementation details out of logs and public artifacts.

Opening an untrusted workspace must not execute repository code or MSBuild targets.
Operator startup `trustedRoots` explicitly grants descendant projects access and
trusted design-time MSBuild evaluation, which may execute repository targets/imports.
Tool requests cannot grant or expand that trust. Language plugins, analyzers and
generators remain disabled. Only explicitly configured or bundled absolute worker
executables may be launched. Workspace authorization comes from server startup.
Refactoring results are previews until a separately tested application contract exists.

Update docs/acceptance.md and docs/task-log.md with evidence. Do not mark authored
code, configured CI, or untested platform builds as passing. Preserve unrelated work.

## Dependent pull or merge requests

Use the curated `dorkpipe-pr-stacks` skill to verify the chain, number its layers,
and show the final landing branch. If the skill is unavailable locally, read the
[pinned DorkPipe skill source](https://github.com/Dockpipe-Industries/dorkpipe/tree/67efed78ef0daf09a79490d6a5128b757d568257/packages/dorkpipe/resolvers/dorkpipe/assets/skills/dorkpipe-pr-stacks).

## Parameter wrapping and method documentation

- When a method or function declaration wraps, keep the first parameter on the
  declaration line. Put each remaining parameter on its own line, indented one
  level from the declaration. Follow language syntax and any required formatter.
- Use language-native documentation comments for public methods and functions,
  such as `///` XML comments in C#. Document private helpers the same way when
  callers need to know about a deadline, a side effect, or a failure condition.
  Describe the contract and meaningful parameters, results, cancellation, and
  failure behavior where they affect callers.

## Structured data and JSON

Apply this rule to authored code, tests, fixtures, and build tooling.

- Use typed request, response, and configuration models for structured data.
  Serialize and parse them through the language's standard library or the
  repository's existing codecs.
- In PipeLang, use `json(...) Record` and the generated codecs for stable
  schemas. Use `JsonNode` for genuinely dynamic payloads and the SDK JSON
  writer for dynamic structures.
- Use serializers or codecs to produce JSON. Compare decoded values when
  testing JSON semantics.
  Never assemble JSON through string concatenation, interpolation, or
  handwritten escaping outside intentional raw test fixtures.
- Tests may use or generate raw JSON when they deliberately exercise malformed
  input, exact wire or stored bytes, protocol framing, or a size or streaming
  limit.
  Document the property or threshold under test and why the fixture needs
  control of the raw input.

## External Code Reviews

- Always create pull requests in draft mode.
- Never mark a pull request as ready for review.
- Never trigger CodeRabbit reviews or re-reviews.
- Address existing CodeRabbit findings when instructed.
- Only a human may authorize an external review.
