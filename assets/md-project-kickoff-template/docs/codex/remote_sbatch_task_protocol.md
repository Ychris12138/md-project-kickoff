# Remote Sbatch Task Protocol

This protocol is required for tasks that implement analysis locally and run it on a remote server with `sbatch`.

Core model:

```text
local repo = edit, test, review, commit, push
remote runtime checkout = pull latest code, run sbatch, inspect logs/results
local project outputs = selected lightweight results for user-facing delivery
```

## Stage 1. Local Implementation And Review Package

Work locally first.

Required steps:

1. Check the rules, current index, relevant definitions, method and analysis plan. Record endpoints and synchronization policy as described in `git_remote_workflow.md`. Keep remote tests and temporary files under the designated test-agent directory, outside shared `/tmp`.
2. Confirm local Git branch and working tree state.
3. Implement code changes in the local repository.
4. Add or update the corresponding `sbatch` script.
5. Run lightweight local correctness checks:
   - unit tests if available
   - script `--help`
   - parser/config checks
   - small fixture/dry-run
   - shell syntax check for `sbatch` scripts when appropriate
6. Prepare a review package for the user before commit/push.

The review package must include:

| Item | Required content |
|---|---|
| Code changes | files changed and purpose |
| Inputs | exact input directories/files |
| Raw data | raw trajectory/topology paths and read-only policy |
| Outputs | exact output root, tables, figures, logs, manifest |
| Sbatch | script path and submit command |
| Resources | partition, nodes/tasks/cpus/memory/time if known |
| Runtime estimate | best estimate and uncertainty |
| Math/method | key formulas, thresholds, windows, statistics |
| Checks | local checks run and pass/fail |
| Risks | assumptions, missing definitions, likely failure modes |

Do not commit/push until the user approves the review package, unless explicitly told to proceed without review.
The Agent must not treat a general request to implement code as approval to run
the remote job.

After approval:

```bash
git status --short --branch
git add <changed files>
git commit -m "<message>"
git push <runtime_remote> <branch>
```

## Stage 2. Remote Update And Sbatch Submission

After pushing local commits:

1. SSH to the server:

```bash
ssh <remote_alias>
```

2. Enter runtime checkout:

```bash
cd <remote_runtime_checkout>
```

3. Update and verify code:

```bash
git fetch
git status --short --branch
git pull --ff-only
git rev-parse HEAD
git status --short --branch
```

4. Compare the full commit ID, branch mapping and tracked changes with the reviewed local version. Resolve discrepancies before running. Run a smoke test using the same worker and representative input within the authorized allocation.

5. Submit the large job only after the smoke test passes:

```bash
sbatch <script> <args>
```

Before a large submission, run a smoke test and verify both log channels:

- `.out` includes the task description, system/run, selected frame or window,
  resolved parameters, output root, start time, end time, and exit status.
- `.err` shows promptly flushed, unbuffered `tqdm`-style frame progress and is
  available for warnings, tracebacks, and diagnostics.
- Array tasks use distinct `.out` and `.err` paths and record task ID, system/run,
  and output directory.
- Aggregation tasks record dependency job IDs, input result root, and output
  summary/figure paths.

Do not submit the large job if either `.out` or `.err` fails this check.

6. Report:

- remote host/alias
- runtime checkout path
- commit hash
- sbatch command
- job id
- log path
- output path
- requested resources
- estimated completion time

If the job will keep running, stop after reporting submission status and wait for the user to notify completion.

## Stage 3. Completion, Retrieval, And Interpretation

When the user reports the job is complete:

1. SSH to remote.
2. Check job/log status:

```bash
cd <remote_runtime_checkout>
tail -n 80 <log file>
```

3. Inspect outputs.
4. Prefer `outputs_manifest.json` for selecting files. Check numerical and scientific evidence separately from execution status before using the outputs for a claim.
5. Retrieve only agreed lightweight results. Put reviewed deliverables in `outputs/final/<analysis_id>/` and checks in `outputs/test/<analysis_id>/`.
6. Analyze results.
7. Report:

- files downloaded to `outputs/final/<analysis_id>/`
- main results
- sanity checks
- caveats
- whether outputs match expected paths/definitions
- next-step recommendations

Never download raw trajectories, full simulation data, or large intermediate outputs unless explicitly approved.

## Required Sbatch Script Checklist

Each `sbatch` script should make these clear:

- project/runtime working directory
- environment activation
- input paths
- raw trajectory/topology paths
- output root
- log path
- analysis id
- command being run
- resource request
- failure behavior

## Result Download Destination

Default local destination:

```text
<local_project_root>/outputs/final/<analysis_id>/
```

If the user gives a project-specific output path, use that instead.

Trial checks and smoke-test artifacts belong under:

```text
<local_project_root>/outputs/test/<analysis_id>/
```

