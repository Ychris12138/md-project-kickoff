# Output manifest

For a formal result, copy `outputs_manifest.template.json` to `outputs_manifest.json` beside the outputs. Keep schema version 1. Skip the manifest for a quick look unless the project requires it.

| Field | Meaning |
|---|---|
| `schema_version`, `analysis_id` | Format version and stable analysis ID |
| `status` | Execution only. Use `planned`, `running`, `complete`, `partial` or `failed`. |
| `generated_at`, `command` | ISO-8601 timestamp and reproducible entry point |
| `outputs` | Relative `path` if possible, `role` (table, figure, report, log, data or other), `description` and `sync` flag. A flag alone grants no transfer permission. |
| `checks` | Each entry has `name`, `status` and `details`. Give the reference, actual observation, verdict and action. Mark unchecked items pending. |

A completed run can fail a scientific check. A row count can verify coverage. A claim about a physical quantity also needs a relevant control or comparison. For example, a program can finish with `status` set to `complete` while `checks` contains this entry.

```json
{
  "name": "sample interval",
  "status": "failed",
  "details": "Batch B log line 12 gives 5 ps per frame. The analysis used 1 ps. Withhold rates and rebuild the time axis."
}
```

Keep conclusions, opposing evidence and the limits of the comparison in the linked report. For a key claim, state how it was independently checked or what remains unverified.

Add `git`, `inputs`, `method`, `remote`, `literature` or `warnings` only when useful. Link a version, checksum or job log when needed to distinguish inputs. Per-output `size_bytes`, `remote_path`, `local_path` and `cite_ready` remain optional.
