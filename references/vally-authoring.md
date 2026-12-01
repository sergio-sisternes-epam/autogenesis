# Vally suite authoring guide

Formerly Waza: this guide replaces the prior behavioural-suite authoring
guidance.

Load this guide when design drafts behavioural evaluation, initialise plans a
new skill's evaluation, or implement authors suite files in explicitly
approved scope.

Autogenesis designs and authors suites for Vally 0.21.0. It never runs suite
tasks against an agent and never makes a model call for evaluation. Authored
suites and model-free validity checks are not behavioural evidence.

## Format and location

- Pin both `@microsoft/vally-cli` and `@microsoft/vally` to exactly `0.21.0`
  when a package owns its Vally tooling.
- For an APM package with a root `SKILL.md`, keep the suite under
  `.apm/evals/<skill>/`. Pass the eval spec explicitly with `-e` / `--eval-spec`;
  no root `.vally.yaml` is needed or shipped. This keeps evaluation data out
  of the installed skill.
- Define `name`, `description`, `type`, `defaults`, inline or referenced
  `stimuli`, `grading_environment` and `scoring` using the pinned Vally eval
  format. Avoid pinning a model in the suite.
- Use `defaults.runs: 3` and `defaults.timeout: 15m` for the Autogenesis
  dogfood suite. The runner controls parallelism and model selection.
- Every stimulus has a unique name. Grader names are unique across the full
  eval file; use lowercase letters, digits and hyphens, and keep each at or
  below 60 characters.
- Stimulus `agent_environment.files` are visible to the agent. Stage grader
  code, baselines and other answer-bearing inputs only through
  `grading_environment.files`.

## Tiers, tags and graders

Use `tags` as a key/value map. Include `tier: gate|quality|trigger`; record
polarity, capability/counter identity and work identity where applicable.

| Tier | Purpose | Typical checks |
|---|---|---|
| `gate` | Protected behaviour that must not regress | Program, file and skill-invocation graders |
| `quality` | Advisory artifact quality | Deterministic checks and optional prompt rubric |
| `trigger` | Dispatch positive cases and near misses | `skill-invocation` |

Prefer deterministic outcome checks. Keep prompt-judge results advisory and
leave the judge model to the runner. `skill-invocation` uses `required` and
`disallowed` skill names; do not describe it as an F1 score. Program graders
receive `EVALUATE_WORKSPACE` and `EVALUATE_GRADER_INPUT`; the latter points to
JSON containing `trajectory.output`. Missing inputs fail closed. Exit status
zero means pass, nonzero means fail, and stdout must remain empty unless the
grader emits the Vally `GraderResult` JSON contract. Send all diagnostic notes
to stderr.

If a grader needs to compare the workspace to a baseline, do not point at a
directory also copied into the agent workspace. Generate a deterministic
manifest, stage it only for grading, materialize it into a temporary directory
at grading time, and always clean that directory.

## Fixtures and versioning

For every deterministic gate, keep known-good reference and known-bad negative
workspaces with ATIF trajectories. Each trajectory records the user prompt,
one `system` step reading `Activated skill: <name>` for each recorded skill
activation, and the final agent message. Re-grade the trajectory against its
matching workspace with `vally grade`; references must pass and negatives must
fail because a grader failed, not because grading errored.

Any grader, threshold, prompt or fixture change increments `suite_version`
with a reason. Keep the version and reason in a comment at the top of
`eval.yaml`. A format-only migration may preserve the suite's authored
prompts, fixture meaning, grader logic and pass bars.

## Model-free validity allowlist

Every Vally invocation below sets both telemetry opt-outs. Only these
model-free checks are permitted within Autogenesis:

1. V1: `VALLY_TELEMETRY_OPTOUT=1 DO_NOT_TRACK=1 vally lint --strict <skill-dir>`
   checks the skill source.
2. V2:
   `VALLY_TELEMETRY_OPTOUT=1 DO_NOT_TRACK=1 vally lint --strict -e <eval.yaml>`
   checks the suite.
3. V3:
   `VALLY_TELEMETRY_OPTOUT=1 DO_NOT_TRACK=1 vally grade -e <eval.yaml> --stimulus <id> --workspace <fixture> --require-pass`
   grades one saved ATIF trajectory piped to stdin. References must exit zero;
   negatives must exit one with a failed grader, not an error.
4. An offline `vally grade` of a static skill-size spec using its locally
   registered grader plugin checks the root `SKILL.md` limit.

Autogenesis never runs `vally eval` or `vally experiment`, never supplies a
judge model, and never enables OTLP export. A subject owner or their CI runs
behavioural evaluation. A manual owner command, outside Autogenesis, may be:

```sh
VALLY_TELEMETRY_OPTOUT=1 DO_NOT_TRACK=1 vally eval \
  -e eval.yaml --skill-dir <installed-skills> --workers 1 --runs 3 \
  --model <agent-model> --judge-model <judge-model> --output-dir <results-dir>
```

Never copy an agent's installed skill directory into the source repository to
make it discoverable; the runner supplies the installed skill paths.

## Evidence and supplied results

Plans use the heading `## Behavioural evaluation (Vally)`. In an implement
experience, record a `vally_suite` evidence block with a nested `validity`
record containing the exact model-free commands, Vally version, exit codes,
fixture verdict counts and output references. Record
`run_status: not-run-by-autogenesis`; suite validity is not behavioural
evidence. If Vally 0.21.0 is unavailable, record
`validity: deferred: vally 0.21.0 unavailable` and the repository-native
structural checks that were actually performed.

Only cite owner-supplied results with provenance: supplier or CI run ID,
timestamp with zone, suite commit and version, whether it matches the authored
suite, Vally and harness versions, models, trials, quoted summary, artifact
location and supplied or computed hash. Label them as supplied; Autogenesis
does not run, re-grade, average or interpret them. Stale results support no
behavioural claim; a supplied red gate is recorded without claiming success.

Derived skills get no suite by default. Draft tasks do not approve suite files;
the approved plan must explicitly include suite-file scope. Preserve
`deferred:<reason>` exactly and do not create suite files or convert counters
when evaluation is deferred.
