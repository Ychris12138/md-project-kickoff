# Project layout

Use this to locate files. No checklist is due at kickoff.

| When | Where |
|---|---|
| First question | `PROJECT_INDEX.md` for current work, `AGENTS.md` for lasting rules. Check `.gitignore` against actual input formats before staging. |
| Shared definitions | `docs/definitions.md` for units, filters and boundaries. `docs/method_registry.md` for active methods and known failures. |
| Formal analysis | Adapt `docs/codex/analysis_contract_template.md` in a working note. Put trials in `outputs/test/` and reviewed results in `outputs/final/` unless project conventions differ. |
| Formal output | See `docs/codex/output_manifest_schema.md`. Use the existing checks array and link the report. |

## Optional Add-ons

Re-run the initializer on the same root without `--force` to fill missing files.

- `--profile minimal` adds the v1 analysis layout.
- `--profile full` adds `git_remote_workflow.md`, `remote_sbatch_task_protocol.md` and literature/migration workflows under `docs/codex/`. Follow the protocol before running Slurm jobs.
- `--with-literature-library` adds local PDFs/notes and a knowledge index. Verify ignore coverage first on existing projects.
- `--agent claude|cursor|all` adds host entry points.
