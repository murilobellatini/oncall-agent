---
type: PRD
title: PRD v0.48.0 Board sync keeps owner moves
release: v0.48.0
version: 0.48.0
issue: 97
spec: SPEC-v0.48.0.md
status: draft
backfilled: false
---
# PRD v0.48.0: Board sync keeps owner moves

**Issue:** [#97](https://github.com/murilobellatini/oncall-agent/issues/97) | **Version:** 0.48.0 | **SPEC:** [SPEC-v0.48.0](SPEC-v0.48.0.md)

**Problem:** the board sync counts old merged pull requests, so a card the owner sends back to In Development jumps back to Acceptance (hit twice on Dec 4, #76 and #91).
**Goal:** the sync never undoes an owner move: 0 cards moved back by an old pull request or an old close.

## Scope

- Ignore pull requests merged before the card's last move into In Development
- A closed issue the owner moved after the close is not moved to Acceptance
- Last move times come from the issue timeline over REST

**Out of scope:** new columns, GraphQL, other sync rules.

## Tasks

- [x] Tests first in `tests/unit/test_sync_board.py`
- [x] `scripts/sync_board.py` rules
- [x] `VERSION` 0.48.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-SB1.1 to AC-SB1.4 in [SPEC-v0.48.0](SPEC-v0.48.0.md).

## Acceptance

You send a card back and it stays in In Development after a sync: [merge queue runs](https://github.com/murilobellatini/oncall-agent/actions/workflows/merge-queue.yml) (owner).

## Evidence

Filled at release: tests and CI run.
