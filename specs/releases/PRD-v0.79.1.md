---
type: PRD
title: PRD v0.79.1 Deck alignment
release: v0.79.1
version: 0.79.1
issue: 150
spec: SPEC-v0.79.1.md
status: in-progress
backfilled: false
---
# PRD v0.79.1: Deck alignment

**Issue:** [#150](https://github.com/murilobellatini/oncall-agent/issues/150) | **Version:** 0.79.1 | **SPEC:** [SPEC-v0.79.1](SPEC-v0.79.1.md)

**Problem:** the five restyled slides are left aligned, with links mixed into the content at the top, unlike the centered layout the deck had (slide 4).
**Goal:** on all five slides the kicker, title and subtitle are centered, the content is centered in the slide, and links, chips and buttons sit centered in one row below it (0 left-aligned headers, 1 link row each).

## Scope

- Slides 1, 3, 5, 6 and 7 of the agenda follow the alignment of slide 4: header centered, content centered, link row last
- Reference links, ADR chips, #nnn chips and buttons move to that last row (Open the architecture, Assignment, schema links, ADR 0012 and the issue chips of slide 7)
- No change of content, sizes or behaviour

**Out of scope:** the Limitations and Next cards of slide 6 (their links are card content), other slides.

## Tasks

- [x] Tests first: `tests/unit/test_deck_consulting.py`, `tests/e2e/test_deck.py`
- [x] Markup and styles of the five slides
- [x] `VERSION` 0.79.1, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-AL1.1 to AC-AL1.4 in [SPEC-v0.79.1](SPEC-v0.79.1.md).

## Acceptance

Open the deck and accept the look: [deck](https://github.com/murilobellatini/oncall-agent/blob/main/docs/site/deck.html) (owner).

## Evidence

`tests/unit/test_deck_consulting.py` and the browser tests in `tests/e2e/test_deck.py`; screenshots at 1280x720 compared with the mock.
