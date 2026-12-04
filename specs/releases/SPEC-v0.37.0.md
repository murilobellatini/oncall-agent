---
type: Spec
title: SPEC v0.37.0 Open items need an owner
release: v0.37.0
version: 0.37.0
issue: 65
prd: PRD-v0.37.0.md
status: in review
---
# SPEC v0.37.0: Open items need an owner

**Issue:** [#65](https://github.com/murilobellatini/oncall-agent/issues/65) | **Version:** 0.37.0 | **PRD:** [PRD-v0.37.0](PRD-v0.37.0.md)

Recommended model: Sonnet. Extends the close gate of [SPEC-v0.27.0](SPEC-v0.27.0.md).

## Test strategy

Unit tests with plain data and a faked REST call, no network, no cost: `tests/unit/test_check_open_items.py`.

## Acceptance criteria

### O1 Open items have an owner
- **AC-O1.1** Given an open item without `(owner)`, when checked, then the check fails and names the issue and the item. *Test: `unit/test_check_open_items`*
- **AC-O1.2** Given every open item marked `(owner)` with a link, when checked, then it passes. *Test: `unit/test_check_open_items`*
- **AC-O1.3** Given an `(owner)` item with no link, when checked, then it fails. *Test: `unit/test_check_open_items`*
- **AC-O1.4** Given only ticked items, or no `Check before closing` list, when checked, then it passes. *Test: `unit/test_check_open_items`*

### O2 Runs on REST
- **AC-O2.1** Given a PR body, when read, then the issues it closes are listed once each. *Test: `unit/test_check_open_items`*
- **AC-O2.2** Given a PR or `--issue`, when run, then each issue is read over REST and the exit code is 1 on any problem. *Test: `unit/test_check_open_items`*

### O3 Wired in
- **AC-O3.1** Given the repo, when read, then CI runs the check on pull request and issue events, pre-push runs it, and the constitution map, templates and skills name the rule. *Test: `unit/test_check_open_items`*

## Mock

```
$ python scripts/check_open_items.py --issue 61
#61: open item with no owner link: Deck published. Tick it, or end it with (owner) and a link.
open items: failed, 1 problem
```

## Tasks

- [x] Tests first: `tests/unit/test_check_open_items.py`
- [x] `scripts/check_open_items.py`, `close_gate.stuck_items`, `open-items.yml`, pre-push
- [x] Constitution map row (within 900 words), templates, skills `issue` and `close`
- [x] Bump `VERSION` to 0.37.0, `CHANGELOG.md`, ACs name their tests
