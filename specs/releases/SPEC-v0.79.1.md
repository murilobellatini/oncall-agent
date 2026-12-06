---
type: Spec
title: SPEC v0.79.1 Deck alignment
release: v0.79.1
version: 0.79.1
issue: 150
prd: PRD-v0.79.1.md
status: in-progress
---
# SPEC v0.79.1: Deck alignment

**Issue:** [#150](https://github.com/murilobellatini/oncall-agent/issues/150) | **Version:** 0.79.1 | **PRD:** [PRD-v0.79.1](PRD-v0.79.1.md)

Recommended model: Sonnet (markup and styles).

## Test strategy

A unit test reads the styles and the markup; a browser test (Playwright, 1280x720, run locally, skipped on pull requests) compares bounding boxes of the title, the content and the link row. The no-loss and link tests of v0.79.0 stay green.

## Acceptance criteria

### AL1 Alignment like slide 4
- **AC-AL1.1** Given slides 1, 3, 5, 6 and 7, then the styles center the header and the content, and the last chunk of each slide is one link and button row. *Test: `unit/test_deck_consulting`*
- **AC-AL1.2** Given the deck at 1280x720, then the kicker, title and link row are centered on the page, the link row is below the content, and the space above and below the block is balanced. *Test: `manual`, browser test `e2e/test_deck` runs locally*

### AL2 Code link and contents button
- **AC-AL1.3** Given slides 1, 3, 5, 6 and 7, then each link row has a GitHub icon link to the code (the repo, or the matching `src/incident_agent` folder) and a Table of contents button. *Test: `unit/test_deck_consulting`*
- **AC-AL1.4** Given any of the five slides, when the Table of contents button is pressed, then the agenda opens with all its items already displayed. *Test: `manual`, browser test `e2e/test_deck` runs locally*

## Tasks

- [x] Tests first
- [x] Markup and styles of the five slides
- [x] `VERSION` 0.79.1, `CHANGELOG.md`, ACs name their tests

## Evidence

`tests/unit/test_deck_consulting.py`, `tests/e2e/test_deck.py`.
