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

### PP2 No live model call in tests
- **AC-PP2.1** Given a test, then no `GEMINI_API_KEY` variable is visible. *Test: `unit/test_no_live_calls`*
- **AC-PP2.2** Given a test that connects to a public host, then it fails with `network is blocked in tests`. *Test: `unit/test_no_live_calls`*
- **AC-PP2.3** Given the model API host, then even the lookup fails and says to use `ScriptedLLM`. *Test: `unit/test_no_live_calls`*
- **AC-PP2.4** Given the workflows and hooks, then only `nightly-run.yml` uses the key, and no other runs a scenario without `--offline`. *Test: `unit/test_no_live_calls`*

### PP3 Critical incidents first
- **AC-PP3.1** Given AGENTS.md and the board skill, then both say a Critical incident opened by CI is fixed before any other card (board step 0). *Test: `unit/test_no_live_calls`*

### PP4 The nightly procedure
- **AC-PP4.1** Given the nightly workflow, then it can be run by hand and its failure step has no schedule-only gate. *Test: `unit/test_no_live_calls`*
- **AC-PP4.2** Given `docs/nightly.md`, then it says when, if it fails, who reacts and how to re-run, and AGENTS.md, the board skill and the issue script link it. *Test: `unit/test_no_live_calls`*

## Tasks

- [x] Tests first
- [x] Docs and skill
- [x] `VERSION` 0.79.4, `CHANGELOG.md`, ACs name their tests

## Evidence

`tests/unit/test_prepush_rule.py`.
