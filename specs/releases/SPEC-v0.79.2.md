---
type: Spec
title: SPEC v0.79.2 Lean, reported nightly run
release: v0.79.2
version: 0.79.2
issue: 4
prd: PRD-v0.79.2.md
status: in-progress
---
# SPEC v0.79.2: Lean, reported nightly run

**Issue:** [#4](https://github.com/murilobellatini/oncall-agent/issues/4) | **Version:** 0.79.2 | **PRD:** [PRD-v0.79.2](PRD-v0.79.2.md)

Recommended model: Sonnet (workflow YAML and small scripts with pure functions).

## Test strategy

Offline unit tests: workflows are read as text, scripts take a fake `gh` and a fake clock. No network, no cost, no model call. The real proof is the next nightly run and the next push to `main`.

## Acceptance criteria

### NR1 Lean nightly (#4)
- **AC-NR1.1** Given `nightly-run.yml`, when read, then only `clean` runs and the other three scenarios are listed as skipped, easy to switch on. *Test: `unit/test_nightly_run`*
- **AC-NR1.2** Given the workflow, when read, then it sets a model that exists in the model list of `llm`. *Test: `unit/test_nightly_run`*

### NR2 Scripted before real (#4)
- **AC-NR2.1** Given the scripted run fails, when the workflow is read, then the real LLM step does not run (it needs the scripted step to succeed). *Test: `unit/test_nightly_run`*
- **AC-NR2.2** Given each run, when it ends, then `check_run.py` finds the report the offline run saved (`runs/<scenario>-<time>/report.json`), compares it with the expected outcome and writes the summary row. *Test: `unit/test_nightly_run`*

### NR3 One Critical issue (#4)
- **AC-NR3.1** Given a failed nightly and no open nightly issue, when the report script runs, then it creates one issue with an emoji title, Priority Critical, status In Development, and a one-shot reproduce command. *Test: `unit/test_nightly_run`*
- **AC-NR3.2** Given a failed nightly and an open nightly issue, when the script runs, then it adds a comment with the result and creates nothing. *Test: `unit/test_nightly_run`*
- **AC-NR3.3** Given a green nightly, then nothing is created or commented. *Test: `unit/test_nightly_run`*

## Tasks

- [x] Tests first
- [x] Workflow and script
- [x] `CHANGELOG.md`, ACs name their tests

## Evidence

After the merge: a green nightly, a green nightly.
