---
type: PRD
title: PRD v0.79.5 Nightly check finds the saved report
release: v0.79.5
version: 0.79.5
issue: 4
spec: SPEC-v0.79.5.md
status: in-progress
---
# PRD v0.79.5: Nightly check finds the saved report

**Issue:** [#4](https://github.com/murilobellatini/oncall-agent/issues/4) | **Version:** 0.79.5 | **SPEC:** [SPEC-v0.79.5](SPEC-v0.79.5.md)

**Issue also closes:** [#167](https://github.com/murilobellatini/oncall-agent/issues/167) (the failure it reported).
**Problem:** the owner's [manual nightly run](https://github.com/murilobellatini/oncall-agent/actions/runs/47664005933) failed: the scripted run saved `runs/clean-<time>/report.json`, but `check_run.py` looked for `runs/clean-*.json` and said "no report".
**Goal:** the nightly compares the report the run just wrote, and the real step starts from a clean folder.

## Scope

- `check_run.py` reads the saved report folder (older single files still work)
- The workflow keeps the scripted reports apart before the real run
- A test runs the same offline command and compares

**Out of scope:** other scenarios, the daily schedule (starts Dec 8).

## Tasks

- [x] Tests first: `tests/unit/test_nightly_run.py`
- [x] `check_run.py` and `nightly-run.yml`

## Spec

Criteria in [SPEC-v0.79.5](SPEC-v0.79.5.md).

## Acceptance

See the SPEC: each criterion names its test; the owner checks the item in the issue (owner).

## Evidence

Unit tests, run in the pre-push hook.
