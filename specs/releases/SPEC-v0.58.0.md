---
type: Spec
title: SPEC v0.58.0 Model fields on cards
release: v0.58.0
version: 0.58.0
issue: 68
prd: PRD-v0.58.0.md
status: draft
---
# SPEC v0.58.0: Model fields on cards

**Issue:** [#68](https://github.com/murilobellatini/oncall-agent/issues/68) | **Version:** 0.58.0 | **PRD:** [PRD-v0.58.0](PRD-v0.58.0.md)

Recommended model: Sonnet (board API and skill text, tests check it).

## Test strategy

Unit tests with a fake `gh` and plain files, no network, no cost: `tests/unit/test_set_models.py`, `tests/unit/test_model_fit.py`.

## Acceptance criteria

### MF Model fields
- **AC-MF1** Given an issue body, when parsed, then `Models: spec X, build Y` gives the two models (Haiku, Sonnet, Opus, any case), and a missing or unknown line gives none. *Test: `unit/test_set_models`*
- **AC-MF2** Given the board, when the script runs, then the fields `Spec model` and `Build model` are created with the three options only if missing. *Test: `unit/test_set_models`*
- **AC-MF3** Given cards and issues, when the script runs, then only differing fields are set, so a second run changes nothing, and `--dry-run` writes nothing. *Test: `unit/test_set_models`*
- **AC-MF4** Given the skills issue, board and pick-model and the guide, when read, then they set the fields, start sub-agents with the `model` parameter and show the script. *Test: `unit/test_set_models`*
- **AC-MF5** Given the constitution, when read, then an Opus agent gets at most 3 loops, then hands its plan to a smaller model, within 900 words. *Test: `unit/test_model_fit`*

## Tasks

- [x] Tests first
- [x] Script, skills, guide block
- [x] `VERSION` 0.58.0, `CHANGELOG.md`, ACs name their tests
