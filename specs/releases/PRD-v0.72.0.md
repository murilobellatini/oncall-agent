---
type: PRD
title: PRD v0.72.0 Visual quality slide
release: v0.72.0
version: 0.72.0
issue: 131
spec: SPEC-v0.72.0.md
status: in-progress
backfilled: false
---
# PRD v0.72.0: Visual quality slide

**Issue:** [#131](https://github.com/murilobellatini/oncall-agent/issues/131) | **Version:** 0.72.0 | **SPEC:** [SPEC-v0.72.0](SPEC-v0.72.0.md)

**Problem:** slide 6 of the deck is a plain table; a development manager cannot read the result in seconds.
**Goal:** three big tiles say it in pictures, model cards and modals hold the numbers for the engineering manager.

## Scope

- Tiles: safety, reliability, recommended model. One card per model: pass bar, 8-tile colour grid, judge dots, mean tokens.
- Scenario tabs as today. A click on a card or tile opens a modal with the numbers per case, flaky metrics and run links.
- All numbers from `docs/benchmark/summary.json`. Limitations and next steps link their issues.

**Out of scope:** per-run rows (the runs are not committed; the modal shows each case as a range), new scenarios.

## Tasks

- [ ] Tests first, then the slide in `deck.html`, `deck.css`, `deck.js`
- [ ] Bump `VERSION`, `CHANGELOG.md`

## Spec

Criteria VQ1 to VQ7 in [SPEC-v0.72.0](SPEC-v0.72.0.md). Mock: `docs/site/mocks/deck-v2/slide6.html`.

## Acceptance

All criteria pass; the owner walks slide 6 and opens one modal.

## Evidence

Filled at release.
