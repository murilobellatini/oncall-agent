---
type: PRD
title: PRD v0.39.0 Close gate in CI and a sparing runner
release: v0.39.0
version: 0.39.0
issue: 65
spec: SPEC-v0.39.0.md
status: draft
backfilled: false
---
# PRD v0.39.0: Close gate in CI and a sparing runner

**Issue:** [#65](https://github.com/murilobellatini/oncall-agent/issues/65) | **Version:** 0.39.0 | **SPEC:** [SPEC-v0.39.0](SPEC-v0.39.0.md)

**Problem:** the close gate runs only by hand, and the merge queue wakes a runner every 15 minutes even when nothing waits.
**Goal:** the gate is a CI check on every pull request, and a workflow runs only when there is something to do.

## Scope

- `close-gate.yml` runs `check_close_gate.py --text` on the issues a PR closes
- `scripts/precheck.py`: REST calls that end the queue and the sync at once when idle
- Merge queue timer from every 15 minutes to hourly (CI completion already starts the queue), CI cancels superseded runs and skips heavy jobs on description edits

**Out of scope:** path filters on required CI jobs (a skipped required check would block merges), moving cards.

## Tasks

- [x] Tests first: `tests/unit/test_gate_ci.py`
- [x] Workflow, precheck script, merge-queue and CI changes, README, ways diagram
- [x] Bump `VERSION` to 0.39.0, `CHANGELOG.md`

## Spec

Criteria AC-X1.1 to AC-X3.2 in [SPEC-v0.39.0](SPEC-v0.39.0.md).

## Acceptance

A PR that closes an issue gets a close gate check; an idle timer run ends after the precheck.

## Evidence

Filled at release: tests and CI run.
