# Design: Vally replaces Waza as the behavioural evaluation format

- Status: approved, implemented in 0.10.0
- Date: 2026-12-01
- Change class: hardening with a breaking contract change (pre-1.0 minor bump)

## Goal

Make [Vally](https://microsoft.github.io/vally/) (`@microsoft/vally-cli`) the
only behavioural evaluation format and model-free validator that Autogenesis
designs for, authors in and documents, across the skill contract, docs, the
dogfood suite, repository tests and CI. Waza survives only as dated history.

## Decisions

Recorded from the repository owner on 2026-12-01:

1. Remove `waza` in 0.10.0 with a clear error.
2. Free checks in CI plus one manual paid eval before merge.
3. Keep only the `SKILL.md` limit, enforced with Vally's skill-size grader.
4. Waza may remain only in the CHANGELOG, the historical scenarios and one
   note.
5. Single package PR, with this design under `docs/design/`.

## Why

- GitHub Copilot Evals, in public preview since 2026-11-17, uses Vally as its
  evaluation engine
  ([changelog](https://github.blog/changelog/2026-11-17-github-copilot-evals-is-now-in-public-preview/)).
- Waza maintainers published a Waza-to-Vally migration mapping and describe
  Waza as being sunset
  ([microsoft/GitHub-Copilot-for-Azure#1817](https://github.com/microsoft/GitHub-Copilot-for-Azure/issues/1817));
  other skill repositories have already migrated
  ([microsoft/aspire-skills#27](https://github.com/microsoft/aspire-skills/pull/27)).
- Vally captures the full trajectory (skill activations, tool calls, output)
  and offers offline re-grading (`vally grade`), which fits the existing
  reference/negative fixture discipline.
- Caveat: `microsoft/waza` is not archived and still publishes releases. This
  is a forward-practice choice; history is kept so a revert stays clean.

## Scope

1. Skill contract: `behavioural_contract` accepts `vally | deferred:<reason>`;
   the plan heading becomes `## Behavioural evaluation (Vally)`; the evidence
   block becomes `vally_suite`; module text, root `SKILL.md`, `AGENTS.md` and
   `CONTRIBUTING.md` follow.
2. Authoring guide: `references/waza-authoring.md` becomes
   `references/vally-authoring.md`.
3. Dogfood suite under `.apm/evals/autogenesis/`: Vally eval spec, program
   graders on Vally's contract, baseline manifests, fixture trajectories,
   README.
4. Scenarios: new current `vally-evaluation-adversarial-v1.yaml`; the Waza
   scenarios become historical.
5. Repository tests, CI, version 0.10.0 and CHANGELOG.

## Non-goals

- Autogenesis does not start running behavioural suites against an agent or
  calling a judge model.
- No dependency on the GitHub Copilot Evals plugin, extension or marketplace.
- No Vally entry in `apm.yml`; no wrapper package.
- No rewrite of dated history (CHANGELOG, historical scenarios).
- No change to what the suite tests: prompts, fixture meaning, grader logic
  and pass bars stay the same; only format and I/O move.

## Current state (before 0.10.0)

- Waza was part of the public contract: `behavioural_contract: waza`, the
  `waza_suite` evidence block, the `## Behavioural evaluation (Waza)` heading
  and a closed model-free allowlist (`waza check`, `waza spec verify`,
  `waza grade` on fixtures).
- 322 matching lines in 30 files, plus 85 hand-authored results fixtures in
  Waza's results format. CI ran no Waza command; it ran the Python tests that
  execute the three program graders with `WAZA_WORKSPACE_DIR`.
- `vally lint --strict .` already passed on the package; the Waza
  `eval.yaml` failed Vally validation (unknown top-level field `skill`).

## Target state

- Format pin: `@microsoft/vally-cli` and `@microsoft/vally` **0.21.0**,
  installed from `.apm/evals/package.json` and its lockfile (`.apm/` is not
  shipped in the installed package). Changing the pin is a versioned design
  change.
- Closed model-free allowlist, always with `VALLY_TELEMETRY_OPTOUT=1` and
  `DO_NOT_TRACK=1`, no model, no OTLP export:
  - V1 `vally lint --strict <subject>`
  - V2 `vally lint --strict -e <suite>/eval.yaml`
  - V3 `vally grade -e <suite>/eval.yaml --stimulus <id> --workspace <fixture> --require-pass`
    fed a fixture trajectory: reference fixtures must pass, negative fixtures
    must fail.
  - Skill size: the static skill-size spec graded offline with
    `vally grade` and the local skill-size grader plugin.
  - Never: `vally eval`, `experiment`, `--judge-model`, `--otlp-endpoint`.
- `behavioural_contract: waza` is rejected with a diagnostic that names
  `vally` as the replacement; it is never mapped silently.

## Mapping

| Waza | Vally 0.21.0 |
|---|---|
| `eval.yaml` with `skill`, `schemaVersion`, `tasks` globs | `eval.yaml` with `name`, `description`, `type`, `defaults`, `stimuli`, `scoring` |
| `.waza.yaml` `paths.evals`, token limits | eval config is passed explicitly; only the `SKILL.md` limit survives (skill-size) |
| `trials_per_task: 3`, `timeout_seconds: 900` | `defaults.runs: 3`, `defaults.timeout: 15m` |
| `parallel: false` | runner flag `--workers 1` |
| `executor: copilot-sdk`, placeholder model | default `copilot-sdk` executor; runner passes `--model` / `--judge-model` |
| `inject_skill_body: false`, `skill_directories` | runner passes the installed skills with `--skill-dir`; skills are discovered, not pasted into the prompt |
| task `context.fixture` | stimulus `agent_environment.files` |
| graders and baselines resolved from the Waza working directory | `grading_environment.files` staged into `.vally-grading/`, hidden from the agent |
| `program`: stdin final output, `WAZA_WORKSPACE_DIR` | `program`: `EVALUATE_WORKSPACE`, `EVALUATE_GRADER_INPUT` (`trajectory.output`), quiet stdout |
| `skill_invocation` (F1 over required skills) | `skill-invocation` with `required` / `disallowed` |
| `prompt` judge (advisory) | `prompt` grader with a stimulus `rubric` (advisory) |
| `file` | `file-exists` / `file-matches` |
| `metrics` weights and thresholds | `scoring.threshold`, `tags.tier`, documented per-tier pass rule |
| flat tag list | `tags` key/value map |
| hand-authored results JSON | fixture ATIF trajectories for `vally grade` |
| `WAZA_NO_UPDATE_CHECK=1` | `VALLY_TELEMETRY_OPTOUT=1`, `DO_NOT_TRACK=1` |

## Findings from a no-model spike

1. Grader `name`s must be unique across the whole eval file.
2. A grader source may not overlap an agent-visible source; Vally lint
   reports `grading-file-src-agent-visible`. The allowlist baselines
   therefore ship as generated JSON manifests next to each subject fixture,
   materialised to a temporary directory at grade time, with a test that
   keeps them in sync.
3. Program graders run in a disposable copy of the workspace that includes
   `.vally-grading/`; the workspace allowlist ignores that root directory.
   Stdout is reserved for an optional GraderResult JSON, so diagnostic notes
   go to stderr.
4. Each hand-authored fixture converts to a minimal ATIF trajectory: user
   prompt, one `system` step `Activated skill: <name>` per recorded
   invocation, and the final agent message. Re-grading two spiked tasks gave
   the expected verdict for all 24 fixtures.
5. Vally 0.21.0 exports `SkillSizeGrader` but the CLI does not register it; a
   small local grader plugin registers it and maps a skill directory to its
   `SKILL.md`. The root `SKILL.md` measures about 4350 o200k tokens against a
   4500 limit.

## Eval cases (new current scenario)

`references/scenarios/vally-evaluation-adversarial-v1.yaml`, successor of
`waza-evaluation-adversarial-v2.yaml`:

1. `no-live-waza-references`: Waza appears only in `CHANGELOG.md`, the two
   historical Waza scenarios and their index entries, and one "formerly
   Waza" note in the authoring guide.
2. `behavioural-contract-vally-only`: `vally` and `deferred:<reason>` are
   accepted; `waza` and `specify` produce the removal diagnostic.
3. `vally-format-version-pinned`: guide, modules, contributor docs, suite
   README, tooling lockfile and CI name the same pin.
4. `telemetry-off-every-command`: every documented `vally` command sets the
   opt-out variables.
5. `autogenesis-never-runs-suite-tasks`: no module or CI step runs
   `vally eval`, `experiment`, `--judge-model` or `--otlp-endpoint`.
6. `suite-lints-strict`: V1 and V2 exit 0.
7. `fixture-verdict-parity`: every reference fixture passes and every
   negative fixture fails under V3.
8. `graders-use-vally-contract`: graders read the Vally environment, fail
   closed without it, and contain no Waza names.
9. `suite-not-shipped`: eval specs are passed explicitly with `-e` / `--eval-spec`;
   `.apm/` and any root `.vally.yaml` stay out of the installed package, while
   `docs/` ships as documentation.
10. `no-vally-apm-dependency`: `apm.yml` and `apm.lock.yaml` dependencies are
    unchanged.

The suite version moves to 22 with the reason "format migration to Vally
0.21.0; prompts, fixture meaning, grader logic and pass bars unchanged".

## Migration for skill authors

- Replace `behavioural_contract: waza` with `behavioural_contract: vally`
  (or `deferred:<reason>`).
- Rename plan sections to `## Behavioural evaluation (Vally)` and evidence
  blocks to `vally_suite`.
- Author suites in the Vally format following
  `references/vally-authoring.md`; run them with the Vally CLI.

## CI

A new `evals` job (Node 24, `npm ci` from the committed lockfile,
telemetry off, read-only permissions, no secrets) runs V1, V2, the V3 fixture
regrade and the skill-size check. No CI job runs `vally eval`.

## Risks

| Risk | Mitigation |
|---|---|
| Vally is pre-1.0 and changes quickly | exact pin and lockfile; pin changes are versioned design changes |
| Grader I/O differs from Waza | parity check over every fixture |
| `skill-invocation` semantics differ from Waza's F1 score | documented; trigger pass bar unchanged |
| Telemetry in CI | opt-out set at job level; scenario smoke |
| Downstream plans using `behavioural_contract: waza` | clear diagnostic, CHANGELOG migration note |

## Rollback

Revert the single 0.10.0 change; 0.9.1 remains the last Waza-format release.

## Test plan

- `python3 -m unittest discover -s scripts -p 'test_*.py'`
- existing source, dependency, store, consumer and readiness CI jobs
- the new `evals` job (V1, V2, V3, skill-size)
- one manual `vally eval` dogfood run before merge, with its cost recorded on
  the pull request
