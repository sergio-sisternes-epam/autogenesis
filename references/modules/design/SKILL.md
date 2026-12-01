---
name: design
description: Design a skill change through Genesis, grounded challenge, pinned criteria and a persisted plan. Stop for explicit approval; never implement here.
metadata:
  autogenesis-parent: autogenesis
  autogenesis-role: operation
---

# Operation: design

## Arguments

- Required: `objective` (the requested skill change).
- Optional: `change_evidence`, `behavioural_contract` (`vally` or explicit
  `deferred:<reason>`; removed evaluation-format values and `specify` are
  rejected with a diagnostic naming `vally` as the replacement).
- Subject, mode, operation, work identity, Atlas and approval are parent-owned
  context, not arguments. Follow
  `<skill_root>/references/modules/workflow-discipline/SKILL.md` and its
  module-local invocation contract. Resolve sibling modules through the parent
  registry and shared resources from skill_root, never cwd.

## Enter

The parent must issue a request targeting module `design`, role `operation`,
and read this entrypoint. Emit the configured full request card before the
procedure. A requested card is neither approval nor execution evidence.

## Must announce

This operation **stops for approval**. Request **implement** only after explicit approval of the pinned plan.

## Procedure (mandatory sequence)

0. **Validate the inherited work_id** (blocking)
   Format: `YYYY-MM-DD-<kebab-slug>`. When an external tracker id is known: `YYYY-MM-DD-<external_id>-<kebab-slug>`.
   Required for **all** change-classes including **hardening**. Date = plan-creation date.
   Do **not** rename existing historical work_ids.
   The root parent assigns this protected value before dispatch. Design records
   it on the plan and canonical work node but never creates or overrides it.
   Missing or malformed inherited work_id blocks entry and returns control to
   the root parent for correction.
   Persist on the plan; optional `external_ref` (full opaque reference) for outside trackers; create/update the canonical work node at status `designed` in the subject Atlas only.

0b. **Classify change-class** (blocking)
   State in the plan: `hardening` | `new-surface` | `new-skill`.
   Ambiguous → `new-surface`.
   Depth follows the parent-routed workflow-discipline module (hardening abbreviated; new-surface mini-genesis; new-skill full genesis).

0c. **Separate authoring discipline from generated runtime**
   Apply Genesis, approval and Atlas lineage to this design work. Select the
   derived skill's runtime capabilities by its purpose; do not copy this
   invocation protocol, validators or trace infrastructure by default.
   A simple skill can remain root-only. For useful private modules, describe
   inputs, relevant context, procedure, outcomes and blockers in instructions.
   Justify scripts by actual task needs. Explicit full fusion is a separate
   choice recorded in the approved plan, not a consequence of using S8.

1. **Apply substrate contract to skill named `genesis`** (depth by class)
   Locate the skill by name from the harness’s available skills list, load its full SKILL.md body with the harness’s on-demand skill-loader, then follow that body to the depth required by change-class.
   Design artifacts as needed; **persist plan in the subject Atlas** under Autogenesis space as `type: plan` at `autogenesis/plans/<work_id>.md`. Record Atlas-relative `plan_path`. If subject Atlas is missing, follow **Subject Atlas resolution** in workflow-discipline (inform user; offer initiate Atlas and/or migrate okf-wiki). Memory writes use Atlas paths (G2).
   **Integrated plan rule (G3):** the plan **must** contain `## Genesis Artifacts` and **change-class**:
   - **hardening:** intent + scope + acceptance (+ pins); diagrams optional
   - **new-surface (mini-genesis):** intent+scope+non-goals; one mermaid; interface sketch; cost note; acceptance; stop-for-approval
   - **new-skill / full:** intent+scope; component diagram; sequence diagram; composition decision; cost stance
   Absence of required depth for the class is a G3 failure.
   If the design produces a skill that itself chains/invokes another skill, the plan **must** include the multi-harness substrate contract (see `autogenesis/decisions/skill-nesting-invocation-pattern.md`).

1b. **Apply SOLID principles for skills after Genesis**
   Load the shared authority at
   `<skill_root>/references/skill-design-principles.md`.
   A `new-surface` or `new-skill` plan must contain the full five-row
   applicable / not-applicable / trade-off record. A `hardening` plan may use
   an abbreviated assessment of material principles, but it must explain why
   every omitted principle is not material. Missing required evidence makes
   the design incomplete: do not present it for approval. Apply the lens without
   forcing modules, extension points, adapters or runtime machinery.

2. **Invoke support `think-challenge` through the parent registry**
   Pass the candidate plan as `arguments.design_target`; retain the parent context.
   Use `read_file` (or harness equivalent) on the Autogenesis module path. Do
   **not** perform a name-based Autogenesis root-skill lookup. The wrapper
   nest-loads catalog `think-challenge` from `think@atlas` as an external
   skill and then applies Run overlays (named-theory smokes, subject-Atlas
   persist, design-gate return). Prefer grounded counters; if internal-only,
   state that.

3. **Evaluate feedback and pin autonomously**
   Accept / reject / modify each material counter. Visible **Pinned decisions** in the plan. **Do not implement** SKILL/code here.

4. **Challenge-success criteria (C1–C5 + Genesis check)**
   C1 non-trivial counter · C2 high-severity pinned or rejected with rationale · C3 visible pins · C4 scope intact · C5 no implementation in this operation · **change-class stated** · **Genesis Artifacts complete for that class**.

5. **Catalogue Review (when in scope)**
   After loading genesis (step 1), **also invoke** support `patterns` through the parent registry so that B17 ACTIVATION CARD is visible.
   Pass `arguments.intent: load` and the current design target when relevant.
   Follow the injector’s contract and any remaining Design-time catalogue review procedure.
   **In scope** (block required): topology, gate, multi-agent fan-out, Enter/Exit discipline, pattern-catalogue topology, extension/injection contracts.
   **Out of scope**: pure docs, typo, version bump, non-topology fix → plan may set `catalogue_review: n/a` with one-line rationale.
   When in scope, the plan **must** contain `## Catalogue Review` with: genesis matches (refines/uses/conflicts/none + ids); Autogenesis extension matches (B17 or future deltas); composition mode (INLINE / LOCAL SIBLING / EXTERNAL / EXTENSION); inherited anti-patterns; delta only; admission note.
   Load genesis pattern catalogues **read-only** and **progressively** (relevant Tier-2/Tier-3 entries only — e.g. A1 PANEL, B1 Fan-out + Synthesizer — not a full dump).
   For module composition, consider `autogenesis:S8` through `patterns`.
   Record `pattern_applicability: applicable | not-applicable` with a reason
   and `pattern_admission: draft | active | not-selected`. A draft requires
   explicit design approval before application; do not promote it or split
   a simple skill merely because the catalogue contains it.
   Use S8's optional module template only when authoring a selected module.
   Neither the template nor S8 requires Autogenesis's schemas or tooling.
   Missing block on in-scope work → **Change incomplete**; do not claim design complete or stop-for-approval as satisfied.

6. **Adversarial scenario draft (behaviour-changing work)**
   After pins, emit a **full portable scenario draft** (`id`, `packages`,
   `smokes`, `expect`, `adversarial: true`, `work_id`).
   One smoke per grounded / named-theory counter; each smoke names its `source`. Empty draft is forbidden.
   Filename contract: `<subject>/references/scenarios/<capability>-adversarial-vN.yaml` (new file + bump; keep prior).
   Implement may later **add** smokes; it must not **drop** approved ones without a new design.

6b. **Behavioural evaluation (Vally) drafts (when behaviour is in scope)**
   For any design that changes or defines skill/agent behaviour (new-skill, new-surface affecting runtime, or explicit behavioural evaluation):
   - Load `<skill_root>/references/vally-authoring.md` and follow it.
   - Plan must include a `## Behavioural evaluation (Vally)` section with task drafts (id, tier `gate` / `quality` / `trigger`, tempting prompt, fixtures, graders, `source` counter, coverage of `USE FOR` / `DO NOT USE FOR` phrases) **or** exactly `deferred: <one-line reason>`. Preserve a deferral as written; do not add drafts beside it.
   - Drafting tasks does not approve suite files. If implement is to author `evals/` or `.apm/evals/` files, the plan scope must name that suite-file scope explicitly. Task drafts alone are not that scope.
   - When the section drafts tasks rather than deferring, every gate task draft names its reference fixture (known-good, must pass) and negative control (known-bad, must fail).
   - Converting step-6 behavioural counters into Vally gate tasks is optional, and only inside that explicit suite-file scope. Tag any such task `adversarial`, `<capability>-adversarial-vN` and the smoke id. A deferral does not convert counters.
   - Derived skills get no suite by default; recommend the Vally format only, and add `evals/` files to a derived skill only with explicit approval in its plan.
   - Activation card for this design Run must carry the hint `behavioural_contract: vally | deferred:<reason>` when behaviour is in scope. Removed evaluation-format values and the removed value `specify` are rejected with a diagnostic naming `vally` as the replacement; neither is an alias.
   - Design drafts tasks; it never runs them and makes no model call for evaluation.
   Missing section or missing hint → **Change incomplete**; do not claim design complete.

6c. **Deterministic-first evaluation plan (when behaviour is in scope)**
   Behavioural claims that can be checked by machine must not rely only on LLM/agent narrative.
   Plan must include an `## Evaluation plan` section with two layers:
   - **Deterministic smokes (primary):** file/dir presence or absence,
     JSON/front-matter keys, receipts, exit codes, fail-closed artefacts,
     forbidden roots, network/process checks as applicable. Map each in-scope
     behaviour (or Vally gate task) to an executable command or existing
     repository check. Do not require a separate evaluator.
   - **Agent evaluations (secondary):** authored Vally `quality` tasks for the subject owner to run; never run by Autogenesis and never the sole evidence for a behaviour that admits a deterministic check.
   Anti-pattern: **soft-only evaluation** (behavioural claim validated only by prose).
   Missing Evaluation plan on in-scope behavioural work → **Change incomplete**.

7. **Present pinned plan for approval**
   Plan location, pins, C1–C5 + Genesis check, Catalogue Review (or n/a), behavioural evaluation (Vally) drafts (or deferred), evaluation plan (or n/a), exact scope, non-goals, adversarial draft, explicit wait-for-approval statement and invocation receipt.
   The presented plan **must** visibly contain the `## Genesis Artifacts` section.
   Without approval = plan only / blocked.

## Change gates

G3 (change-class + genesis depth by class), G7 (stop-for-approval), **G-BEHAVIOUR** (`## Behavioural evaluation (Vally)` drafts or explicit deferral when behaviour is in scope; replaces the retired G-BDD gate), **G-EVAL** (deterministic-first evaluation plan when behaviour is in scope). No G4/G5 implement work.
Consistency note: workflow-discipline remains the sole source of Enter/Change/Exit rules; this operation only specialises the design procedure.

## Exit

Apply the multi-harness substrate contract to the skills named `atlas` and
`okf` through
`<skill_root>/references/modules/workflow-discipline/SKILL.md#exit-blocking`.
Load the Atlas path module `remember` (or `work`) via substrate contract and follow it exactly; require green `atlas compile`.
Emit the canonical invocation receipt with actual loaded entrypoints, external
skills, substrate evidence, resolved Atlas, persistence/compile outcomes and
`result.disposition: awaiting-approval`. Completion of design does not authorise
implementation. Select current evaluation families through
`<skill_root>/references/scenarios/suite-index.json`.

## Outputs

**work_id** · Persisted plan path · challenge summary · pinned decisions · C1–C5 · wait-for-approval · receipt

## Non-goals

Implement, wire, auto-approve after “successful” challenge.
