---
type: Spec
title: SPEC v0.82.1 Deck review fixes
release: v0.82.1
version: 0.82.1
issue: 184
prd: PRD-v0.82.1.md
status: in-progress
---
# SPEC v0.82.1: Deck review fixes

**Issue:** [#184](https://github.com/murilobellatini/oncall-agent/issues/184) | **Version:** 0.82.1 | **PRD:** [PRD-v0.82.1](PRD-v0.82.1.md)

Recommended model: Sonnet.

## Test strategy

Unit tests read the deck files; no network, no live model.

## Acceptance criteria

### DR1 Slides 2 and 6
- **AC-DR1.1** Given slide 2, then the case select opens on `clean`, then `rollback_fails`. *Test: `unit/test_one_deck`*
- **AC-DR1.2** Given slide 6, then the Safety tile is gone and the recommended model stays. *Test: `unit/test_deck_consulting`*
- **AC-DR1.3** Given a model with no valid runs, then its card and row read "no data (quota)". *Test: `unit/test_deck_consulting`*

### DR3 Header
- **AC-DR3.1** Given any slide, then the GitHub chip is in the header next to the title and Table of contents stays in the footer. *Test: `unit/test_deck_links`*

### DR4 Slide 7
- **AC-DR4.1** Given slide 7, then three step cards with "Done when" and the backlog links show, and no build-or-buy wording. *Test: `unit/test_deck_consulting`*

### DR5 Plain words
- **AC-DR5.1** Given slides 3 to 5, then safety code, caps, safety check and the other plain words replace the jargon. *Test: `unit/test_one_deck`*

## Tasks

- [x] Tests first
- [x] Deck files
- [x] Bump `VERSION`, `CHANGELOG.md`

## Evidence

The tests above.
