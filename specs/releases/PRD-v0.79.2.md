---
type: PRD
title: PRD v0.79.2 Lean, reported nightly run
release: v0.79.2
version: 0.79.2
issue: 4
spec: SPEC-v0.79.2.md
status: in-progress
---
# PRD v0.79.2: Lean, reported nightly run

**Issue:** [#4](https://github.com/murilobellatini/oncall-agent/issues/4) | **Version:** 0.79.2 | **SPEC:** [SPEC-v0.79.2](SPEC-v0.79.2.md)

**Problem:** the last [nightly run](https://github.com/murilobellatini/oncall-agent/actions/runs/47264760492) was red (no report) and nobody was told.
**Goal:** a lean nightly (one scenario, scripted before real) that opens one Critical issue on failure and never a second.

## Scope

**#4 Nightly run** ([workflow](https://github.com/murilobellatini/oncall-agent/blob/main/.github/workflows/nightly-run.yml))
- Only the lean scenario `clean` runs; `rollback_fails`, `injection` and `flaky_tools` stay skipped until the owner turns them on
- A model that works is set for the real run
- Two stages: the scripted run first, the real LLM run only if the scripted one passes
- A failed run opens one Critical issue straight in In Development, with an emoji, and a one-shot command to reproduce
- A new failure adds its result as a comment to the open issue, never a second issue
- The result is compared with the expected outcome (`scripts/checks/check_run.py`)

**Out of scope:** the main CI work (#149, [PRD-v0.79.3](PRD-v0.79.3.md), same PR), turning the other three scenarios on, the cron schedule (the owner decides), publishing the deck.

## Tasks

- [x] Tests first for every criterion in the SPEC
- [x] Workflow `nightly-run.yml`, script `scripts/ci/nightly_issue.py`
- [x] `CHANGELOG.md`, ACs name their tests

## Spec

Criteria NR1 to NR3 in [SPEC-v0.79.2](SPEC-v0.79.2.md).

## Acceptance

The next nightly run is green: [nightly runs](https://github.com/murilobellatini/oncall-agent/actions/workflows/nightly-run.yml) (owner).

## Evidence

Filled at release: unit tests, the green runs, the new release.
