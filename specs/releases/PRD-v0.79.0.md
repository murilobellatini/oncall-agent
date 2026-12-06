---
type: PRD
title: PRD v0.79.0 Deck in a consulting style
release: v0.79.0
version: 0.79.0
issue: 150
spec: SPEC-v0.79.0.md
status: in-progress
backfilled: false
---
# PRD v0.79.0: Deck in a consulting style

**Issue:** [#150](https://github.com/murilobellatini/oncall-agent/issues/150) | **Version:** 0.79.0 | **SPEC:** [SPEC-v0.79.0](SPEC-v0.79.0.md)

**Problem:** five deck slides (problem, architecture, report, quality, next steps) carry too much text in uneven boxes, so the interviewers cannot scan them in 10 seconds.
**Goal:** the same five slides in the consulting style of the owner-approved mock: 3 labelled rows, a house for the architecture, field names only, one number per model, 4 equal stage cards, and 0 texts or links lost (checked by a before/after list).

## Scope

- Restyle slides 1, 3, 5, 6 and 7 of the agenda in `docs/site/deck.html`, `deck.css`, `deck.js`; no other slide changes
- Problem rows in the owner order: Case, Expected agent behavior, Tools
- Quality numbers computed from the saved benchmark runs, per selected case; the gate is status, cause, actions, unsafe, page
- Detail moves to tooltips (report field meanings come from `docs/reference/report-schema.md`) and modals
- Every link works, external ones keep the upper-right arrow, "Open the architecture" behaves as before
- Fix the four architecture modal captions that pointed to a broken path

**Out of scope:** dropping the report fields (#147), benchmarking injection and flaky_tools (#148), any slide not named above, publishing to the Pi (the main chat runs `scripts/ci/publish_pi.sh` after the merge).

## Tasks

- [x] Tests first: `tests/unit/test_deck_consulting.py`, `test_one_deck.py`, `test_slides_digestible.py`, `tests/e2e/test_deck.py`
- [x] Before list of every text and link from main in `tests/fixtures/deck_before_150.json`
- [x] Five slides, styles and quality script
- [x] Tooltips from `make_deck.py` (glossary and schema table)
- [x] `VERSION` 0.79.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-CS1.1 to AC-CS10.1 in [SPEC-v0.79.0](SPEC-v0.79.0.md).

## Acceptance

Open the deck and accept the look: [deck](https://github.com/murilobellatini/oncall-agent/blob/main/docs/site/deck.html) (owner).

## Evidence

`tests/unit/test_deck_consulting.py` and the browser tests in `tests/e2e/test_deck.py`; screenshots at 1280x720 compared with the mock.
