---
type: PRD
title: PRD v0.61.0 One deck, one story
release: v0.61.0
version: 0.61.0
issue: 110
spec: SPEC-v0.61.0.md
status: done
backfilled: false
---
# PRD v0.61.0: One deck, one story

**Issue:** [#110](https://github.com/murilobellatini/oncall-agent/issues/110) | **Version:** 0.61.0 | **SPEC:** [SPEC-v0.61.0](SPEC-v0.61.0.md)

**Mock:** [mock 4](https://muriloapps.dpdns.org/downloads/oncall-agent/mocks/one-deck/mock4.html) ([repo copy](../../docs/site/mocks/one-deck/mock4.html)), for the owner to approve

**Proposed contract change, for the owner:** the headline budget in `scripts/check_slides.py` rises from 8 to 12 words, because slide 3 is the owner's wording. Nothing else in the budget moves.

**Problem:** the interview has two decks (landing slides and `deck.html`) with 7 slides plus 4 drilldowns, sound code and no single storyline, so the reader picks a path instead of following one.
**Goal:** one deck of exactly 8 slides, each title its message, at most 3 short points and one number or example per slide, silent, inside the slide budget; 1 deck file instead of 2.

## Scope

- Slide 3 shows all 4 scenarios, each with its origin (asked by the brief, or added) and outcome, read from `deck-data.js`, with the live model name and a benchmark line that says "in progress" until #115
- One deck, 8 slides, titles of 12 words or fewer, in order:
  1. The first shift of every incident, automated
  2. The ask, as I understood it
  3. Fixes what it can, wakes a human only when it must
  4. The simplest design that works
  5. Safety lives in code, not in the prompt
  6. One loop, one report
  7. I decide, AI builds, tests prove
  8. Road to production
- No sound; one deck only. #110 owns all deck, slides, old landing and playground files under `docs/site`, so other cards leave them alone
- Numbers read from `deck-data.js`, built from the real Gemini runs ([#111](https://github.com/murilobellatini/oncall-agent/issues/111)): resolved, escalated, unsafe, test count, tagged releases; never typed
- Slide 7 shows the right model per task: Opus designs the concept in at most 3 loops, Sonnet or Haiku builds, tests prove
- Spec-driven development named as a design choice for delivery: little time, so focus on the right things
- The extra deck, the landing slides, the drilldowns and `sound.js` merge into it or go
- Links point to the single report HTML ([#107](https://github.com/murilobellatini/oncall-agent/issues/107)) and, optionally, the playground ([#108](https://github.com/murilobellatini/oncall-agent/issues/108)); the CLI demo is enough for Monday

**Out of scope:** building the report page (#107) and the playground (#108); new agent behaviour; narration or sound.

## Tasks

- [x] Mock for the owner to approve
- [x] Tests first
- [x] Deck, data and cleanup
- [x] Bump `VERSION` to 0.61.0, `CHANGELOG.md`

## Spec

Criteria AC-OD1.1 to AC-OD4.2 in [SPEC-v0.61.0](SPEC-v0.61.0.md). Same issue and version as this PRD.

## Acceptance

All criteria pass; the owner walks the deck once as the interview would (the check on #110).

## Evidence

Filled at release: tests, `python scripts/check_slides.py docs/site/deck.html`, the [deck](https://muriloapps.dpdns.org/downloads/oncall-agent/deck.html).
