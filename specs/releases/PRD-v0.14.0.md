---
type: PRD
title: PRD v0.14.0 The six-slide answer deck
release: v0.14.0
spec: AC-D1
status: in progress
issue: 21
backfilled: false
---
# PRD v0.14.0: The six-slide answer deck

**Issue:** [#21](https://github.com/murilobellatini/oncall-agent/issues/21)

**Problem:** the assignment has five deliverables and four interview topics, and no single page answers them with proof from the code.
**Goal:** one HTML deck, six slides plus one drill-down per scenario, each slide led by a diagram, every claim linked to the code and every number read from the committed run files.

## Scope

- `docs/site/deck.html` with `deck.css` and `deck.js`, in the look of the landing page (same tokens, icons, diagrams)
- `scripts/make_deck.py` writes `docs/site/deck-data.js` from `docs/sample-runs/*.json` and the logs next to them
- A `tradeoffs` diagram in `scripts/make_diagrams.py`
- The four report JSONs committed next to their logs, checked against the logs
- A link to the deck from the landing page header

**Out of scope:** changing the agent, the landing page slides or the playground.

## Tasks

- [x] Commit each scenario's report JSON next to its log and check log against report
- [x] `scripts/make_deck.py` and `docs/site/deck-data.js`
- [x] Tradeoffs diagram
- [x] Deck page: six slides, four drill-downs, keyboard and tap navigation
- [x] Tests AC-D1.1 to AC-D3.5
- [x] Screenshots checked at desktop and phone width

## Spec

AC-D1.1 to AC-D3.5 in [SPEC](../SPEC.md).

## Acceptance

All AC-D criteria; the slide budget check passes for the deck and the landing page.

## Evidence

Filled at release.
