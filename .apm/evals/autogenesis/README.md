# Autogenesis dogfood eval suite

The suite covers protected design and implementation behaviour, Atlas
boundaries, help and discussion routing, dispatch, and one advisory plan-quality
signal. Its authored prompts, grader logic, fixtures and pass bars are unchanged
from the previous suite format.

```text
suite_version: 22
suite_version_reason: format migration to Vally 0.21.0; prompts, fixture meaning, grader logic and pass bars unchanged
format: vally 0.21.0
work_id: 2026-12-01-vally-evaluation
run_status: not-run-by-autogenesis
```

Any grader, threshold, prompt or fixture change bumps `suite_version` with a
recorded reason. A version bump is never bundled silently with the skill change
it describes.

## Run boundary

Autogenesis authors and validates suites; it never runs suite tasks against an
agent or calls a model for evaluation. The repository and CI use only Vally's
free, model-free lint and offline fixture-grading checks. A subject owner or
their CI may run the behavioural suite under their own token, budget,
environment and network policy.

## How to run

Install the candidate Autogenesis skill and every required skill into a
disposable consumer first. Include the required `atlas`, `okf`, `discuss` and
`think` skills, plus `genesis` when needed. Point `--skill-dir` at the installed
skills, not this source checkout. The run is a manual, paid owner action and is
not part of Autogenesis or its CI.

```sh
VALLY_TELEMETRY_OPTOUT=1 DO_NOT_TRACK=1 vally eval \
  -e .apm/evals/autogenesis/eval.yaml \
  --skill-dir <installed-skills> \
  --workers 1 --runs 3 \
  --model <agent-model> --judge-model <judge-model> \
  --output-dir <results-directory>
```

The runner chooses both models and owns the resulting run data. Do not treat
fixture re-grading, lint, or authored suite metadata as behavioural evidence.

## Reading the suite

The twelve stimuli are inline in `eval.yaml`. `tags.tier` marks each as `gate`,
`quality` or `trigger`; optional tags record polarity, capability, counter and
work identity. Baseline subject manifests and grader sources are staged only
in the grading environment under `.vally-grading/`, not in agent-visible
files.

`skill-invocation` checks named activations against `required` and `disallowed`
skills. It is not the former F1 score: read the grader's pass/fail result and
the actual activation evidence, not an aggregate precision/recall measure.
The optional prompt grader on the quality stimulus is advisory.

## Fixtures and pass rule

Each fixture has a workspace and a minimal ATIF trajectory. `reference*`
variants are known-good and must pass; `negative*` variants are known-bad and
must fail. The Python tests regenerate the committed baseline manifests from
the subject fixture trees and compare them byte-for-byte.

The authored pass rule is not enforced by Autogenesis:

- Every `gate` stimulus must pass in every trial; one failed trial is a red
  gate.
- `quality` is advisory and should be read with its reported uncertainty.
- `trigger` performance must meet the 0.9 accuracy threshold, including
  activation for positive cases and no activation for near misses.

## Model-free validity

The repository re-grades all 85 authored trajectories and checks the root
`SKILL.md` size offline. These checks show that the suite parses and its
deterministic graders distinguish known-good from known-bad states; they say
nothing about agent behaviour.

Historical validity record: prior-format evidence was removed during the
0.10.0 migration.
