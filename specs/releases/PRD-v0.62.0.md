---
type: PRD
title: PRD v0.62.0 Remove what is not core
release: v0.62.0
version: 0.62.0
issue: 109
spec: SPEC-v0.62.0.md
status: draft
backfilled: false
---
# PRD v0.62.0: Remove what is not core

**Issue:** [#109](https://github.com/murilobellatini/oncall-agent/issues/109) | **Version:** 0.62.0 | **SPEC:** [SPEC-v0.62.0](SPEC-v0.62.0.md)

**Problem:** old mocks, a planned spec in its own folder, a migration fixture and 37 scripts in one flat folder hide what the agent and the spec flow need.
**Goal:** the tree shows only what is core. Nothing core goes, and every removed file has no caller.

## Scope

- Delete `specs/mocks/`, `tests/fixtures/spec_before_split.md`, `scripts/backfill_steps.py` and `scripts/regen_samples.py`
- Move the always-on intake text into issue #1, then delete `specs/planned/`
- Merge `check_docstrings.py` and `check_nesting.py` into one check
- Group the scripts that stay into `checks/`, `generators/`, `board/`, `ci/` and `hooks/`
- Fix the links to removed paths

**Out of scope:** the old report views ([#107](https://github.com/murilobellatini/oncall-agent/issues/107)), the real Gemini samples and their regenerate command ([#111](https://github.com/murilobellatini/oncall-agent/issues/111)), scenario JSON and CLI ([#108](https://github.com/murilobellatini/oncall-agent/issues/108)), journey pages and `journey/<case>/report.html`, ADRs, specs, skills, and every deck and slide file ([#110](https://github.com/murilobellatini/oncall-agent/issues/110)).

## Tasks

- [x] Spec drafted in a draft PR
- [ ] Owner moves the card to In Development (gate 1)
- [ ] Build as in the SPEC tasks, after #111 merged

## Spec

Criteria AC-RC1.1 to AC-RC3.3 in [SPEC-v0.62.0](SPEC-v0.62.0.md).

## Acceptance

The shorter tree and the new scripts index read right (owner), and `scripts/dev.sh test` and `check` are green.

## Evidence

Filled at release: test run, CI run, tree before and after.
