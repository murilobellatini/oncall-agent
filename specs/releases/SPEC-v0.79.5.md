---
type: Spec
title: SPEC v0.79.5 Nightly check finds the saved report
release: v0.79.5
version: 0.79.5
issue: 4
prd: PRD-v0.79.5.md
status: in-progress
---
# SPEC v0.79.5: Nightly check finds the saved report

**Issue:** [#4](https://github.com/murilobellatini/oncall-agent/issues/4) | **Version:** 0.79.5 | **PRD:** [PRD-v0.79.5](PRD-v0.79.5.md)

Recommended model: Sonnet.

## Test strategy

Offline unit tests, no network, no cost.

## Acceptance criteria

### NR4 Compare what was saved
- **AC-NR4.1** Given the offline run of the workflow, when it ends, then `check_run.py` finds `runs/clean-<time>/report.json` and accepts it; with no report it still fails. *Test: `unit/test_nightly_run`*

## Tasks

- [x] Tests first
- [x] Code and docs
- [x] `VERSION`, `CHANGELOG.md`, ACs name their tests

## Evidence

`tests/unit`, run by the pre-push hook.
