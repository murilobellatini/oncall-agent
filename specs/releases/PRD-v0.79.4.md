---
type: PRD
title: PRD v0.79.4 Tests run only in pre-push
release: v0.79.4
version: 0.79.4
issue: 164
spec: SPEC-v0.79.4.md
status: in-progress
---
# PRD v0.79.4: Tests run only in pre-push

**Issue:** [#164](https://github.com/murilobellatini/oncall-agent/issues/164) | **Version:** 0.79.4 | **SPEC:** [SPEC-v0.79.4](SPEC-v0.79.4.md)

**Problem:** agents ran the full tests by hand and again in pre-push, which doubles the load on the Pi.
**Goal:** one place runs tests and checks: the pre-push hook. Commit often, push once.

## Scope

- One line in [CONSTITUTION.md](https://github.com/murilobellatini/oncall-agent/blob/main/CONSTITUTION.md) (word cap kept) and AGENTS.md step 5 and Rules
- Skill `deliver` step 2 states the rule; `close` has no manual run
- A unit test guards the rule
- Tests never make a live model call (key removed, network blocked, tests prove it); the real model runs only in the nightly
- Critical incidents opened by CI are fixed first (skill `board` step 0, AGENTS.md)
- [docs/nightly.md](https://github.com/murilobellatini/oncall-agent/blob/main/docs/nightly.md): when it runs, failure, who reacts, re-run; runs every night until the owner turns it off

**Out of scope:** changing the hook itself.

## Tasks

- [x] Test first: `tests/unit/test_prepush_rule.py`
- [x] Constitution, AGENTS.md, skill `deliver`, run-it-yourself note
- [x] `VERSION` 0.79.4, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria PP1 to PP4 in [SPEC-v0.79.4](SPEC-v0.79.4.md).

## Acceptance

Read the rule: [AGENTS.md](https://github.com/murilobellatini/oncall-agent/blob/main/AGENTS.md) (owner).

## Evidence

`tests/unit/test_prepush_rule.py`.
