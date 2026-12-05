---
type: Spec
title: Spec v0.73.1 Deck run link and tile fit
release: v0.73.1
version: 0.73.1
issue: 135
prd: PRD-v0.73.1.md
status: in-progress
---
# SPEC v0.73.1: Deck run link and tile fit

**Issue:** [#135](https://github.com/murilobellatini/oncall-agent/issues/135) | **Version:** 0.73.1 | **PRD:** [PRD-v0.73.1](PRD-v0.73.1.md)

One link in `deck.html` and one CSS rule in `deck.css`. Effort: minutes.

## Test strategy

One unit test in `tests/unit/test_one_deck.py`, no browser.

## Acceptance criteria

### RL1 Slide 6
- **AC-RL1.1** Given slide 6, when read, then it links to `run-it-yourself.md#create-your-own-case`. *Test: `unit/test_one_deck`*
- **AC-RL1.2** Given the recommended model tile, when the name is long, then it wraps inside the tile instead of overflowing. *Test: `unit/test_one_deck`*
- **AC-RL1.3** Given `specs/SPEC.md`, when read, then it is an index of 70 lines or less (was 60 in AC-RT6.1), so each release adds its row. *Test: `unit/test_spec_migration`*

## Tasks

- [x] Test first
- [x] Link, CSS, `VERSION`, `CHANGELOG.md`
