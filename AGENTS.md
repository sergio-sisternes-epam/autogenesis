# Repository instructions

## Package boundary

This repository is one APM root-skill package. `apm.yml`, `SKILL.md`,
and `references/` are authoritative package source. Do not introduce a
`packages/` tree or marketplace manifest.

## Layout

- `SKILL.md`: root Autogenesis skill and version surface.
- `references/`: module entrypoints, the shared skill-design principles,
  scenarios, and templates.
- `apm.yml`: package metadata and immutable direct dependency pins. The
  separately versioned `discuss@atlas` dependency is the durable discussion
  mechanism; do not add an Autogenesis `discuss` operation or path proxy.
- `apm.lock.yaml`: committed APM 0.39.4 dependency resolution.
- `.atlas/github.com/sergio-sisternes-epam/autogenesis-atlas`: mutable-main
  store gitlink, checked out at the reviewed commit.
- `atlas-mesh.json` and `.gitmodules`: mutable store identity/configuration.
- `scripts/`: deterministic local and CI release checks.
- `.github/`: pinned CI/release automation and contribution templates.

Autogenesis v0.9.0 has 22 parent-routed modules and no `discuss` operation.
Think support modules nest-load catalog `think@atlas`; they do not vendor
forked think procedure. The root `SKILL.md` owns the version surface and
module registry; module
arguments cannot override parent-owned subject, mode, operation, work
identity, Atlas, or approval. The removed path surface has no aliases.

`references/modules/patterns/references/parent-routed-skill-module.md` is the
Autogenesis-scoped S8 draft pattern, not an additional registry module. Keep B17 active, Genesis
read-only, and draft application/admission distinct from implementation approval.

S8 is instruction-first for derived skills. Do not turn this repository's
invocation schemas, validators, role metadata or release tooling into required
generated runtime. Keep generic review conditional on the target's declared
architecture and integrations. The optional module template is a passive
authoring resource, not a new export. Domain scripts and explicitly approved
full fusion remain valid.

Apply `references/skill-design-principles.md` after Genesis in formal design,
initialisation and applicable package review. New-surface and new-skill plans
require the five-row evidence record; hardening may use an abbreviated material
assessment. SOLID is mandatory consideration, not structural compliance:
preserve root-only skills, allow reviewed and versioned semantic change, assess
Liskov substitution only for claimed interchangeability, and do not introduce
speculative abstractions or semantic validators.

Autogenesis has no external evaluator dependency. Current scenarios are
portable specifications; run applicable commands with repository tools and
record actual evidence. GitHub CI remains the final release gate.

Behavioural evaluation is authored, not run. Autogenesis designs and authors
upstream Waza eval suites (pinned at Waza 0.40.0, eval `schemaVersion: "1.4"`,
results `schemaVersion: "1.8"`)
following `references/waza-authoring.md`, and never runs suite tasks against
an agent or makes a model call for evaluation. The only Waza commands it may
run are the model-free validity checks V1-V3 in that guide, each with
`WAZA_NO_UPDATE_CHECK=1`; their output is validity evidence, not behavioural
evidence. Running suites belongs to the subject owner or its CI. Waza is not
an APM dependency; do not add it, any wrapper or agent-spec to `apm.yml`, and
do not add CI jobs, Copilot tokens or model-request permissions that run it.
The agent-spec/Gherkin gate is retired.

## Generated state

Commit `apm.lock.yaml`. Never commit `apm_modules/` or disposable harness
deployments such as `.agents/`, `.claude/`, `.grok/`, or `.kiro/`. Regenerate
the lock only with the pinned APM CLI after an intentional manifest change.
Do not hand-edit generated lock entries.

## Validation

Run `python3 -m unittest discover -s scripts -p 'test_*.py'` first with a
Python 3.12 interpreter (`python3.12`, or `python3` if it reports 3.12). For
release-sensitive work, follow `CONTRIBUTING.md`. Public github.com consumers
do not need a personal access token for public catalog and package sources.
This repository's CI passes only the read-only workflow job token to
`apm marketplace add`; lock replay and consumer installs are
unauthenticated. Do not expose normal `gh` credentials in logs or
files. Do not suppress the two documented dependency anchor warnings, and do
not accept additional warnings without review.

Do not create, move, delete, or push tags; publish releases; change repository
settings; or update global APM consumers as part of local release preparation.
