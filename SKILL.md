---
name: md-project-kickoff
description: "Start or resume a research or code-analysis project with local Git, a short project index and a testable question. Use for project setup, analysis design or adding verification, literature and SSH/Slurm workflows."
---

# MD Project Kickoff

Use the user's language. Treat their expectation as a hypothesis.

**Independent review?** Before reading history, follow the [review protocol](assets/md-project-kickoff-template/prompts/independent_review_prompt.md). Use only authorized inputs and safety rules. Skip ordinary startup. Disclose prior exposure to answers.

## Ordinary startup

- Advice, design alone or read-only interpretation: work in chat without editing files.
- Existing project: read its rules, current index and relevant sources. Reuse the layout and active methods. Avoid broad scans. Add scaffolding only when needed.
- New project: resolve the intended root from context. From the skill directory run the initializer. Omit `--question` if unknown.

```bash
python3 scripts/init_project_kickoff.py --target "/absolute/project/path" --question "Research question"
```

Default `lite` creates local Git, `.gitignore`, `AGENTS.md` and `PROJECT_INDEX.md`. Keep raw data read-only. Check ignore rules before staging. No implicit commit, push, job, paid run, transfer or cleanup.

**Keep the index to a few lines.** Replace placeholders with known facts and links. Give the question, what must be comparable, the cheapest check that could change the decision and what would make you reconsider. Ask only about gaps that change the method, conclusion, cost or permissions. Stop after design unless implementation was requested.

## As needed

- **Exploration** — a brief plan suffices. Track choices that affect interpretation.
- **Formal results** — before seeing outcomes, fix definitions, control, tolerance and stopping rule in an existing note or [contract](assets/md-project-kickoff-template/docs/codex/analysis_contract_template.md). Preserve earlier criteria and results. Check execution, numbers and scientific assumptions. Separate run status from the supported claim in the [manifest and report](assets/md-project-kickoff-template/docs/codex/output_manifest_schema.md).
- **Key claim** — test the strongest alternative. Propose independent recalculation of the decisive step. Identify shared sources and checks still missing.
- **Handoff** — update only changed decisions, evidence links and next action. Mark superseded choices. Keep recurring errors, corrections and recheck conditions beside the method. Add regression tests when useful.
- **Remote** — follow [Git setup](assets/md-project-kickoff-template/docs/codex/git_remote_workflow.md) and [Slurm review](assets/md-project-kickoff-template/docs/codex/remote_sbatch_task_protocol.md). Get user review before commit, push or submission. Match revisions, smoke-test both logs and retrieve only agreed small artifacts.

Read templates in place. To add files, rerun without `--force`. `--profile minimal` retains the v1 analysis layout. `--profile full` adds literature and remote protocols. See [options and prompts](assets/md-project-kickoff-template/README.md).
