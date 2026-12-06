---
type: Spec
title: SPEC v0.79.4 Tests run only in pre-push
release: v0.79.4
version: 0.79.4
issue: 164
prd: PRD-v0.79.4.md
status: in-progress
---
# SPEC v0.79.4: Tests run only in pre-push

**Issue:** [#164](https://github.com/murilobellatini/oncall-agent/issues/164) | **Version:** 0.79.4 | **PRD:** [PRD-v0.79.4](PRD-v0.79.4.md)

Recommended model: Sonnet (text and one small test).

## Test strategy

One unit test reads the docs and skills as text. No network, no cost.

## Acceptance criteria

### PP1 One place runs the tests
- **AC-PP1.1** Given CONSTITUTION.md and AGENTS.md, then both say tests run only in pre-push and never by hand before pushing. *Test: `unit/test_prepush_rule`*
- **AC-PP1.2** Given AGENTS.md workflow step 5, then it is the rule, not a manual test and check run. *Test: `unit/test_prepush_rule`*
- **AC-PP1.3** Given the skills `deliver` and `close`, then they keep "push once" and never ask for a manual test or check run. *Test: `unit/test_prepush_rule`*
- **AC-PP1.4** Given the constitution, then it stays at 900 words or fewer. *Test: `unit/test_prepush_rule`*

## Tasks

- [x] Tests first
- [x] Docs and skill
- [x] `VERSION` 0.79.4, `CHANGELOG.md`, ACs name their tests

## Evidence

`tests/unit/test_prepush_rule.py`.
