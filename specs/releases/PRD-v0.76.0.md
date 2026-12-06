---
type: PRD
title: PRD v0.76.0 Remove what is not core
release: v0.76.0
version: 0.76.0
issue: 109
spec: SPEC-v0.76.0.md
status: done
backfilled: false
---
# PRD v0.76.0: Remove what is not core

**Issue:** [#109](https://github.com/murilobellatini/oncall-agent/issues/109) | **Version:** 0.76.0 | **SPEC:** [SPEC-v0.76.0](SPEC-v0.76.0.md)

**Problem:** dead scripts, old mocks, a planned spec and a migration fixture hide what the agent and the spec flow need.
**Goal:** the first cut of the tidy-up: delete what nothing calls, keep every must-show feature, change no behaviour.

## Scope

- Delete `backfill_steps`, `bundle_docs`, `precheck`, `show_report`, `specs/mocks/`, `specs/planned/` (its text lives in issue #1) and the migration fixture, with the tests that only covered them.
- Drop the `dev.sh` verbs `report` and `bundle`; `dev.sh journey` calls the module and `scripts/journey.py` goes.
- A new test keeps them gone.

**Out of scope (a follow-up card, from the v0.71.0 draft):** `ci_cost` and `ci_explain` (workflows, budget file and diagram edits), folding scripts into `checks/`, `board/`, `ci/` and the other folders, folding journey and report modules.

## Tasks

- [x] Tests first (see the SPEC)
- [x] Delete the dead files, trim their tests, docs and indexes
- [x] Bump `VERSION`, `CHANGELOG.md`

## Acceptance

Every criterion passes in the traceability report; `dev.sh test` and `dev.sh check` are green.
