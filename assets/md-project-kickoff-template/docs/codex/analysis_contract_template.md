# Analysis contract

Use this for a result someone will rely on. Copy the relevant lines into a working note or update an existing plan. The agent drafts it. Omit irrelevant fields. A quick exploration needs only a question, a check and a next decision.

## Before inspecting the result

- **Scope** — analysis ID, workstream, exploratory or confirmatory, allowed edits, read-only inputs and cost limit.
- **Question** — quantity, groups or systems, conditions that must match. State the strongest alternative and one observation that would weaken the proposed explanation.
- **Inputs** — paths, batch/run range, provenance or version, fields and units. Specify exclusions, missing runs and outliers. Link to logs or a checksum where the version is ambiguous.
- **Method** — definition, physical assumptions and limits. Fix applicable filters, coordinate/PBC conventions, time windows, thresholds, statistics and uncertainty. Cite the source of consequential choices.
- **First test** — the cheapest comparison that distinguishes the explanations. Predict what each would show. Give a control, known solution or reference, tolerance and its basis.
- **Decision** — what permits the next step, requires recomputation, or leaves the question open? Note changes needing the researcher's decision.
- **Reproduction** — code revision, parameters, command, trial and final paths, expected artifacts. For remote work link the review package prepared under `docs/codex/remote_sbatch_task_protocol.md`.

Hold confirmatory criteria fixed. If a change after seeing results could alter the claim, retain the original, explain the impact and agree on the new test. Label retrospective exploration and identify fresh evidence needed for confirmation.

## Checks for the intended claim

Choose checks that could reveal a material error. For each, record the reference, observation, verdict and action in the existing report or manifest.

| Check | What to verify |
|---|---|
| Execution | Correct inputs, environment, coverage, logs and output integrity. |
| Numerical | Units, intermediate values, control and error bounds. Test the checker on a known failure if its verdict is decisive. |
| Scientific | Applicable assumptions, boundaries, comparability, sensitivity and conflicting evidence. Check literature conditions before borrowing a criterion. |
| Independent, when justified | Recompute the decisive step from allowed inputs or challenge an alternative mechanism without seeing the original derivation. Identify common dependencies. |

Report the run state separately from the supported claim, contrary evidence, scope, unresolved checks and next action. If a check fails, limit the affected claim and identify the earliest step to revisit.
