---
type: PRD
title: PRD v0.82.1 Deck review fixes
release: v0.82.1
version: 0.82.1
issue: 184
spec: SPEC-v0.82.1.md
status: in-progress
---
# PRD v0.82.1: Deck review fixes

**Issue:** [#184](https://github.com/murilobellatini/oncall-agent/issues/184) | **Version:** 0.82.1 | **SPEC:** [SPEC-v0.82.1](SPEC-v0.82.1.md)

**Problem:** the red-flag review found jargon, a tile that proves little, a slide 2 that opens on the worst case and a slide 7 about build or buy.
**Goal:** a deck that reads in plain words and ends on three trust steps.

## Scope

- Safety tile removed; slide 2 opens on the clean case; empty model row labelled "no data (quota)"
- GitHub chip in the header next to the title
- Slide 7 as three step cards like the approved [mock](../../docs/mocks/deck-next-steps/slide7b.png)
- Plain words on slides 3 to 5 and the trade-offs diagram

**Out of scope:** code, scenarios, new live runs (the live model runs only in the nightly workflow).

## Tasks

- [x] Tests first
- [x] Deck files, data and diagram
- [x] `VERSION` 0.82.1, `CHANGELOG.md`

## Spec

Criteria DR1.1 to DR5.1 in [SPEC-v0.82.1](SPEC-v0.82.1.md).

## Acceptance

Open the deck and read slides 2 to 7 against the issue (owner).

## Evidence

`tests/unit/test_deck_consulting.py`, `tests/unit/test_one_deck.py`, `tests/unit/test_deck_links.py`.
