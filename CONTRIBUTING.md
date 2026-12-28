# Contributing

## Prerequisites

| Tool | Required version | Purpose |
|---|---|---|
| Git | 2.x | Source and gitlink verification |
| Python | 3.12 | Repository-owned checks |
| APM CLI | 0.39.4 | Lock replay, frozen install and audit |

Use any available Python 3.12 interpreter (`python3.12` if installed, or the
default `python3` when it reports 3.12). Public github.com consumers do not
need a personal access token for public catalog and package sources. CI reads
the reviewed catalog snapshot directly from its immutable raw-content URL,
avoiding GitHub API rate limits during registration.

```text
python3 - <<'PY'
import sys
print(sys.version)
PY
```

Never print, persist, or commit credentials. Do not expose normal `gh`
credentials in logs or files.

## Issues and pull requests

Use the GitHub issue templates in `.github/ISSUE_TEMPLATE/` for bugs and
feature requests. Do not file public issues for vulnerabilities; report them
through a
[private GitHub security advisory](https://github.com/sergio-sisternes-epam/autogenesis/security/advisories/new).

External substantive work needs a linked issue first. Maintainer-authored
small docs or maintenance may skip that wait. Open pull requests with
`.github/PULL_REQUEST_TEMPLATE.md`. Confirm human scope approval before agent
implementation, except for maintainer-authored small docs or maintenance. The
GitHub author owns the change, including any agent-generated diffs, and must
not open the pull request as an unattended GitHub author.

## Repository contract

The package root contains `SKILL.md` and `apm.yml`. Direct dependency refs in
`apm.yml` are marketplace objects (`name` + `marketplace:
atlas`). Use this object form rather than `package@marketplace` string
shorthand in the manifest. Atlas also declares the exact marketplace commit
`b012e92ef10aaaee451e99253ea2968066521ec7` so its reviewed release remains
stable when the catalog default changes. Register the `atlas` catalog at
snapshot `7d6fac35f4d3042f6d4b178b9a6d6323287ce1af`: Discuss v0.5.0 uses an
unversioned transitive Atlas dependency, so the snapshot keeps the complete
graph compatible with the reviewed Atlas release. Catalog entries resolve to
released tags, and their exact resolutions are committed in `apm.lock.yaml`.
The lock is generated state: commit it, but never edit it by hand.
`apm_modules/` and harness deployment directories are disposable and must
remain untracked.

For a remote consumer root, `resolved_ref` must be the exact requested ref or
the full pinned commit SHA. `resolved_commit` must be a full lowercase SHA
equal to the mandatory `--expected-revision`. Consumer dependency refs must
equal their pinned commits. Tag-form refs in the committed root lock are
accepted only when its bytes match the reviewed SHA-256 digest
`3d6c9f1161e305bc1291078c8850046db2ce26007276cf93a93c20cd4a07fcaf`.

Autogenesis v0.9.0 has 22 parent-routed modules and no `discuss` operation.
Think support modules nest-load catalog `think@atlas`; they do not vendor
forked think procedure. The root `SKILL.md` owns the version surface and
module registry. Module
arguments cannot override parent-owned subject, mode, operation, work
identity, Atlas, or approval, and the removed path surface has no aliases.

The Autogenesis Atlas uses mutable `main` semantics in `.gitmodules` and
`atlas-mesh.json`; the gitlink itself must match the reviewed commit. Updating
the store pointer requires separate store evidence and review.

`discuss@atlas` is a direct external dependency. Do not add a local
`references/modules/discuss/SKILL.md` or `references/paths/discuss.md` adapter
or discussion-mode routing to Autogenesis. Changes identified through a
Discuss session must return through the normal Autogenesis design and
approval flow.

## Local checks

Install the hash-pinned test parser, then run the focused offline suite with
a Python 3.12 interpreter. A missing parser fails the suite; it is not skipped:

```text
python3 -m pip install --require-hashes -r scripts/requirements-test.txt
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/release_readiness.py
python3 scripts/dependency_contract.py
python3 scripts/store_contract.py
```

Register the catalog (required `--name`; do not use alias `me` or default
`atlas-marketplace`), then replay the exact dependency lock and audit
source:

```text
apm marketplace add \
  https://raw.githubusercontent.com/sergio-sisternes-epam/atlas-marketplace/7d6fac35f4d3042f6d4b178b9a6d6323287ce1af/.claude-plugin/marketplace.json \
  --name atlas
apm lock --no-policy --target agent-skills
python3 scripts/audit_source.py --jobs 8
```

The source audit has a 720-second wall-clock deadline, measured from the
start of the file audits. Each file's timeout is the minimum of 300 seconds,
a 60-second per-file cap, and the time remaining before that deadline. The
timeout is not divided by the file count. A file that cannot start before
the deadline fails as not audited, and a timed-out file fails closed with
no retry.

CI replays the dependency lock with `apm lock` and requires the committed
lock to remain byte-identical.

For the complete consumer checks:

```text
python3 scripts/validate_consumer.py --target agent-skills
python3 scripts/validate_consumer.py --target claude,codex,copilot,cursor,gemini,grok-build,kiro,opencode,windsurf
```

These validators require Autogenesis itself, matching metadata, provenance,
exact locks, stable frozen replay and a green APM audit. Transitive skills
are expected. They reject extra owned exports and altered nested assets.
Legitimate APM link transformations are constrained, not arbitrary drift.

Module behavior is governed by the root router, module instructions and their
linked contract. Do not introduce a generic runtime validator solely to enforce
instruction-level routing. Use actual tool/file evidence for behavioural
claims. Current suites come from
`references/scenarios/suite-index.json`; never rewrite historical suite bodies.
Local checks support implementation; final acceptance is GitHub CI, including
the pinned Linux APM artifact and both consumer profiles.

The additive `atlas-contract-compatibility-adversarial-v1` scenario covers
current and legacy contract admission, including rejected storage cases.
Its source-test smokes use the normal Python 3.12 test environment. For its
storage-matrix smoke, set `ATLAS_CLI` to `scripts/atlas.py` in a disposable
Atlas v0.13.1 checkout at `b012e92ef10aaaee451e99253ea2968066521ec7`, set
`PKG_subject` to this candidate root, and execute that smoke's `cmd` with
the same interpreter. It verifies the exact checkout/version, uses native
init and the pinned public legacy contract, byte-preserved in a disposable
init scaffold without the fixture's unrelated example pages, and
checks rejected cases and zero writes with `validate --dry-run --json`.
No ambient installed Atlas fallback is allowed. A missing prerequisite or
symlink privilege is a reported failure, not a passing skip; Linux can run
the symlink cases when Windows cannot. These are deterministic CLI/source
checks, not a behavioural evaluation or an Atlas CLI crash reproduction.

S8 (`autogenesis:S8`) is a draft pattern resource, not a new module export.
Keep applicability reasons and draft/active admission explicit in design and
review guidance. Known-use entries need actual evidence; do not count the
21 leaves of one package as independent adoptions. Pattern changes must preserve
B17 and the single invocation authority. New scenario suites extend the current
index without rewriting existing YAML bodies.
Scenario files are evaluator-neutral specifications. Execute applicable
commands through tools already available in the repository and retain actual
output; no separate evaluator is required. GitHub CI remains the final
release gate.

Behavioural suites are authored in the upstream Waza format (Waza 0.40.0,
eval `schemaVersion: "1.4"`, results `schemaVersion: "1.8"`) at
`<subject>/evals/<skill>/`, or at
`<subject>/.apm/evals/<skill>/` when the subject is an APM package with a root
`SKILL.md` (this repository's dogfood suite is `.apm/evals/autogenesis/`),
following `references/waza-authoring.md`. Autogenesis never runs suite tasks
against an agent and makes no model call for evaluation. It may run only the closed
model-free allowlist (`waza check`, `waza spec verify` without the semantic
flag, and `waza grade` of deterministic graders against authored reference and
negative fixtures), always with `WAZA_NO_UPDATE_CHECK=1`, and records the
result as validity evidence with `run_status: not-run-by-autogenesis`, never
as behavioural evidence. Running a suite belongs to the subject owner or its
CI under their own token and budget; supplied results may be cited only with
the provenance block in the guide. Do not add Waza, a wrapper or agent-spec
to `apm.yml`, and do not add CI jobs that run Waza.

The invocation authority and repository checks above govern Autogenesis, not
all S8 adopters. Preserve the instruction-first boundary in design, initialise,
templates and review facets: no mandatory generated framework or validator.
Evaluate representative derived outputs as well as this repository's source.
Keep fixtures and their evidence out of generated runtime bundles; report
unavailable live evaluation explicitly rather than treating source checks as
proof of agent behavior.

Formal designs apply
`references/skill-design-principles.md` after Genesis. New-surface and
new-skill plans require the full five-row applicable / not-applicable /
trade-off record; hardening may abbreviate the assessment to material
principles. Review meaning through plans, scenarios and actual design evidence.
The Python source-contract tests enforce only the shared authority's presence
and resolvable Markdown linkage. Portable scenario smokes additionally assert
the stable OCP/LSP, approval, prospective-adoption and no-machinery guidance;
neither proves semantic design quality. Do not add semantic validators or force
modularization.

## Reviewed dependency divergence

Do not remove direct OKF: two Autogenesis modules invoke it directly.
Catalog Atlas v0.13.1 and Discuss v0.5.0 now resolve nested OKF/Atlas through
the same marketplace pins as this root. There are no reviewed graph
divergences. Any new divergence requires an explicit dependency review.

Released pins from `apm.lock.yaml`:

| Direct package | Released pin | Resolved commit |
|---|---|---|
| Atlas | `v0.13.1` | `b012e92ef10aaaee451e99253ea2968066521ec7` |
| OKF | `v0.2.1` | `5246f7b193b58a32ac8a15fc76aedf37c42b042c` |
| Discuss | `v0.5.0` | `480fc5fc9f0b1c280cd2301dccbf76ff63ddbc4e` |
| Think | `v0.1.0` | `874613a67018c74ee95f857416fb315d2f80b92b` |

## Consumer version pins

The public README documents only the Atlas marketplace install. Git-tag
and target-specific consumer commands stay here.

Keep these commands on the same version as `apm.yml`:

```text
apm install sergio-sisternes-epam/autogenesis#v0.9.1 --target agent-skills
```

```text
apm install sergio-sisternes-epam/autogenesis#v0.9.1 --target claude,codex,copilot,cursor,gemini,grok-build,kiro,opencode,windsurf
```

Do not update any global consumer yet. After a release, and only with
explicit approval, prefer an immutable dependency:
  `sergio-sisternes-epam/autogenesis#v0.9.1`.

## Release handoff

1. Keep `apm.yml`, `SKILL.md`, both consumer version-pin install commands
   above, the bug-report example, the current changelog section, and
   changelog links on one version.
2. Regenerate `apm.lock.yaml` with APM 0.39.4 only when dependency declarations
   change, then verify every expected commit.
3. Run the local checks and obtain normal review before merge.
4. After merge, manually dispatch **Autogenesis CI** with the exact current
   `main` SHA. Its final stable check must report
   `release_readiness_decision=ready-to-tag`.
5. Hand the exact SHA and matching `vX.Y.Z` name to an authorized maintainer.
   Tag creation/push requires separate approval and must use an annotated tag.
6. The tag workflow verifies the remote object in `refs/release-tags/`, reruns
   reusable CI against the immutable package source, and re-verifies immediately
   before creating the GitHub Release.

Never move, delete, overwrite, or reuse a pushed release tag. Never create a
tag, push, publish a release, change repository settings, or update a global
APM consumer during local preparation.

The stable required-check names are **Release metadata**, **APM source
integrity**, **Frozen dependency graph**, **Atlas store validation**,
**Consumer install (agent-skills)**, **Consumer install (stable-runtimes)**,
and **Release readiness decision**. Protect `main` with those names, require
current branches and review, and protect `v*` tags against update/deletion.
Repository settings remain an administrator-owned action outside this change.
