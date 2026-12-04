---
type: Spec
title: SPEC v0.48.0 Board sync keeps owner moves
release: v0.48.0
version: 0.48.0
issue: 97
prd: PRD-v0.48.0.md
status: draft
---
# SPEC v0.48.0: Board sync keeps owner moves

**Issue:** [#97](https://github.com/murilobellatini/oncall-agent/issues/97) | **Version:** 0.48.0 | **PRD:** [PRD-v0.48.0](PRD-v0.48.0.md)

Recommended model: Sonnet (one script, pure functions).

## Test strategy

Unit tests on the pure functions `current_round_states` and `next_move`, no network, no cost: `tests/unit/test_sync_board.py`. The card's current column is its last move, so the time of its last `project_v2_item_status_changed` event is the time it entered In Development.

## Acceptance criteria

### SB1 Owner moves stick
- **AC-SB1.1** Given a card in In Development and a pull request merged before its last move there, when synced, then the card stays. *Test: `unit/test_sync_board`*
- **AC-SB1.2** Given the same card and a newer merged pull request that closes it, when synced, then it moves to Acceptance. *Test: `unit/test_sync_board`*
- **AC-SB1.3** Given a card with no earlier round, when synced, then nothing changes from before. *Test: `unit/test_sync_board`*
- **AC-SB1.4** Given a closed issue whose card the owner moved after the close, when synced, then it is not moved to Acceptance. *Test: `unit/test_sync_board`*

## Tasks

- [x] Tests first
- [x] `scripts/sync_board.py`
- [x] `VERSION` 0.48.0, `CHANGELOG.md`, ACs name their tests
