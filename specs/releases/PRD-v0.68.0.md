---
type: PRD
title: PRD v0.68.0 Protect main
release: v0.68.0
version: 0.68.0
issue: 74
spec: SPEC-v0.68.0.md
status: draft
backfilled: false
---
# PRD v0.68.0: Protect main

**Issue:** [#74](https://github.com/murilobellatini/oncall-agent/issues/74) | **Version:** 0.68.0 | **SPEC:** [SPEC-v0.68.0](SPEC-v0.68.0.md)

**Problem:** main is unprotected, so a red check does not block a merge and anyone can push to it.
**Goal:** the exact ruleset is written down and tested; the owner applies it once, safely.

## Scope

- `.github/main-ruleset.json` and `docs/protect-main.md` with the apply and undo commands

**Out of scope:** applying the ruleset (the queue runs inside `ci`, so only the owner can prove it still merges).

## Tasks

- [x] Tests first in `tests/unit/test_main_ruleset.py`
- [x] Ruleset file and guide
- [x] `VERSION` 0.68.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-PM1 to AC-PM3 in [SPEC-v0.68.0](SPEC-v0.68.0.md).

## Acceptance

You apply the ruleset from the [guide](https://github.com/murilobellatini/oncall-agent/blob/main/docs/protect-main.md) and see a direct push refused (owner).

## Evidence

Filled at release: tests and CI run.
