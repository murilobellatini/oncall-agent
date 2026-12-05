---
type: PRD
title: PRD v0.71.0 Remove what is not core
release: v0.71.0
version: 0.71.0
issue: 109
spec: SPEC-v0.71.0.md
status: draft
backfilled: false
---
# PRD v0.71.0: Remove what is not core

**Issue:** [#109](https://github.com/murilobellatini/oncall-agent/issues/109) | **Version:** 0.71.0 | **SPEC:** [SPEC-v0.71.0](SPEC-v0.71.0.md)

**Problem:** 40 entries in a flat `scripts/`, 13 journey modules and 14 report modules hide what the agent and the spec flow need.
**Goal:** the bare minimum that keeps the CLI (`run`, `scenarios`, `journey`, `samples`, `benchmark`, `golden`), the journey HTML, the one deck, the benchmark, the spec-driven checks and gates, and the agent core. It lands last, v0.71.0, after #74 (v0.68.0), #108 (v0.69.0) and #107 (v0.70.0): the final tidy-up.

## Scope

- Delete 6 dead scripts (`backfill_steps`, `bundle_docs`, `ci_cost`, `ci_explain`, `precheck`, `show_report`), `specs/mocks/`, `specs/planned/` and the migration fixture
- Fold tiny scripts into 5 (`check_code`, `gates`, `releases`, `make_diagrams`, `sync_board`) and group the rest in `checks/`, `board/`, `ci/`, `generators/`, `hooks/`
- Fold journey modules (15 to 11) and the small report modules left after #107
- Final validation: deck, journeys, CLI scenario, benchmark, `dev.sh test` and `check`

**Out of scope:** the old report views ([#107](https://github.com/murilobellatini/oncall-agent/issues/107)), real runs ([#111](https://github.com/murilobellatini/oncall-agent/issues/111)), what the deck, real runs, benchmark and scenario CLI do ([#110](https://github.com/murilobellatini/oncall-agent/issues/110), [#111](https://github.com/murilobellatini/oncall-agent/issues/111), [#115](https://github.com/murilobellatini/oncall-agent/issues/115), [#108](https://github.com/murilobellatini/oncall-agent/issues/108): their files move, never change), journey behaviour, ADRs, specs, skills.

## Tasks

- [x] Spec drafted in a draft PR
- [ ] Owner moves the card to In Development (gate 1)
- [ ] Build as in the SPEC tasks, last: after #74, #108 and #107 (#111, #110 and #115 are on main)

## Spec

Criteria AC-RC1 to AC-RC5 in [SPEC-v0.71.0](SPEC-v0.71.0.md).

## Acceptance

The shorter tree reads right (owner) and the final validation in AC-RC5 is true.

## Evidence

Filled at release: test run, CI run, tree before and after.
