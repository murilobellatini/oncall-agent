---
type: PRD
title: PRD v0.59.0 Protect main
release: v0.59.0
version: 0.59.0
issue: 74
spec: SPEC-v0.59.0.md
status: draft
backfilled: false
---
# PRD v0.59.0: Protect main

**Issue:** [#74](https://github.com/murilobellatini/oncall-agent/issues/74) | **Version:** 0.59.0 | **SPEC:** [SPEC-v0.59.0](SPEC-v0.59.0.md)

**Problem:** main is unprotected, so a red check does not block a merge and anyone can push to it.
**Goal:** the exact ruleset is written down and tested; the owner applies it once, safely.

## Scope

- `.github/main-ruleset.json` and `docs/protect-main.md` with the apply and undo commands
- The ruleset ships disabled; only the owner applies it

**Risk:** our merge queue runs inside the `ci` job, so a required `ci` check is still pending while the queue merges. GitHub may report the PR as blocked. The admin bypass (through a pull request) should allow it, but only a real merge proves it. So an agent never applies the ruleset; the owner does, with a one-command undo.

**Out of scope:** applying the ruleset.

## Tasks

- [ ] Tests first in `tests/unit/test_main_ruleset.py`
- [ ] Ruleset file and guide
- [ ] `VERSION` 0.59.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-PM1 to AC-PM3 in [SPEC-v0.59.0](SPEC-v0.59.0.md).

## Acceptance

Owner check: apply the ruleset, queue a green PR and see it merge, then try a direct push to main and see it refused (owner).

## Evidence

Filled at release: tests and CI run.
