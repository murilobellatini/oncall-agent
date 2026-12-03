---
type: Spec
title: SPEC v0.27.0 Close only via Acceptance
release: v0.27.0
version: 0.27.0
issue: 65
prd: PRD-v0.27.0.md
status: in review
---
# SPEC v0.27.0: Close only via Acceptance

**Issue:** [#65](https://github.com/murilobellatini/oncall-agent/issues/65) | **Version:** 0.27.0 | **PRD:** [PRD-v0.27.0](PRD-v0.27.0.md)

Recommended model: Sonnet.

## Design

- `scripts/close_gate.py`: pure rules, no network. `unticked(body)` reads the items under `**Check before closing**`; an item ending with `(owner)` is the owner's, the others are the agent's.
- `sync_board.next_move` gets the count of unticked agent items: more than 0 means no move. A closed issue whose card is not in Acceptance or Done moves to Acceptance.
- `scripts/check_close_gate.py`: reads the board and issues (REST, one call per page), prints one line per problem, exit 1 on any.
- The rule text is in the constitution only; the skills point to it.

## Test strategy

Unit tests with plain data, no network, no cost: `tests/unit/test_close_gate.py` and `tests/unit/test_sync_board.py`.

## Acceptance criteria

### G1 Closed outside Acceptance
- **AC-G1.1** Given a closed issue whose card is in Backlog, Specification, Spec Review or In Development, when checked, then it is reported. *Test: `unit/test_close_gate`*
- **AC-G1.2** Given a closed issue whose card is in Acceptance or Done, when checked, then it is not reported for its column. *Test: `unit/test_close_gate`*
- **AC-G1.3** Given a closed issue outside Acceptance and Done with no unticked agent items, when synced, then its card moves to Acceptance. *Test: `unit/test_sync_board`*

### G2 Reason comment
- **AC-G2.1** Given a closed issue with no comment and a card not in Done, when checked, then it is reported as closed without a reason. *Test: `unit/test_close_gate`*
- **AC-G2.2** Given a closed issue with a comment, when checked, then it is not reported. *Test: `unit/test_close_gate`*

### G3 Ticked items
- **AC-G3.1** Given an issue body, when read, then the unticked items under `Check before closing` are listed, split into agent items and owner items (`(owner)`). *Test: `unit/test_close_gate`*
- **AC-G3.2** Given a card with unticked agent items, when synced, then it does not move to Acceptance. *Test: `unit/test_sync_board`*
- **AC-G3.3** Given a card in Acceptance with unticked agent items, when checked, then it is reported, and the owner items are listed without failing. *Test: `unit/test_close_gate`*

### G4 One rule
- **AC-G4.1** Given the constitution, when read, then the rule `Close only via Acceptance` appears once, with a map row, and the file has 900 words or less. *Test: `unit/test_close_gate`*
- **AC-G4.2** Given the skill `close`, when read, then it points to the constitution and asks for a reason comment and the ticks before Acceptance. *Test: `unit/test_close_gate`*

## Mock

```
$ python scripts/check_close_gate.py
#62: closed, card in In Development, expected Acceptance or Done
#62: closed without a reason comment
#65: 1 unticked item the agent can verify: A card with unticked items is caught
close gate: failed, 3 problems
```

## Tasks

- [ ] Tests first: `tests/unit/test_close_gate.py`
- [ ] `scripts/close_gate.py`, `scripts/check_close_gate.py`, `sync_board.py` moves
- [ ] Constitution rule and map row within 900 words; skills `close` and `board`
- [ ] Bump `VERSION` to 0.27.0, `CHANGELOG.md`, ACs name their tests
