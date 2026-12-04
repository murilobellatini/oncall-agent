---
type: PRD
title: PRD v0.58.0 Model fields on cards
release: v0.58.0
version: 0.58.0
issue: 68
spec: SPEC-v0.58.0.md
status: draft
backfilled: false
---
# PRD v0.58.0: Model fields on cards

**Issue:** [#68](https://github.com/murilobellatini/oncall-agent/issues/68) | **Version:** 0.58.0 | **SPEC:** [SPEC-v0.58.0](SPEC-v0.58.0.md)

**Problem:** cheap work can run on a strong model and costly work on a weak one, and the card does not say which.
**Goal:** each card names the model for its spec and its build; sub-agents start on it; Opus is capped at 3 loops.

## Scope

- Board fields `Spec model` and `Build model` (Haiku, Sonnet, Opus) and `scripts/set_models.py`
- Skills `issue`, `board`, `pick-model` and the guide use them; the constitution holds the Opus cap

**Out of scope:** choosing models automatically without the skill, cost reporting.

## Tasks

- [x] Tests first in `tests/unit/test_set_models.py`
- [x] Script, skills, guide block
- [x] `VERSION` 0.58.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-MF1 to AC-MF5 in [SPEC-v0.58.0](SPEC-v0.58.0.md).

## Acceptance

Every card in Spec Review has both fields, and you read the Opus cap in the [constitution](https://github.com/murilobellatini/oncall-agent/blob/main/CONSTITUTION.md) (owner).

## Evidence

Filled at release: tests and CI run.
