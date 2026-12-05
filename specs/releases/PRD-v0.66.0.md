---
type: PRD
title: PRD v0.66.0 Deck v2, the solution map
release: v0.66.0
version: 0.66.0
issue: 110
spec: SPEC-v0.66.0.md
status: draft
backfilled: false
---
# PRD v0.66.0: Deck v2, the solution map

**Issue:** [#110](https://github.com/murilobellatini/oncall-agent/issues/110) | **Version:** 0.66.0 | **SPEC:** [SPEC-v0.66.0](SPEC-v0.66.0.md)

**Mock:** [deck v2, mock 3](https://muriloapps.dpdns.org/downloads/oncall-agent/mocks/deck-v2/mock3.html) ([repo copy](../../docs/site/mocks/deck-v2/mock3.html)), for the owner to approve; [mock 2](https://muriloapps.dpdns.org/downloads/oncall-agent/mocks/deck-v2/mock2.html) and [mock 1](https://muriloapps.dpdns.org/downloads/oncall-agent/mocks/deck-v2/index.html) is kept. It replaces the 8 slides of [PRD-v0.61.0](PRD-v0.61.0.md).

**Proposed contract change, for the owner:** the slide budget in `scripts/check_slides.py` stays for normal slides, and a slide marked `data-dense` may hold up to 120 words, 8 cards and 8 link chips, because the problem statement and the report map must show every detail on one page. Nothing else moves; the headline budget stays at 12 words.

**Problem:** the interviewers have 15 minutes and no map of the codebase, so each question starts from zero in the walkthrough.
**Goal:** one deck of 9 screens (landing, agenda, 7 slides) that gives a high-level picture of the solution, so each question lands on one slide and is then answered in the code.

## Scope

- Screens in order, each title its message:
  - -1 Landing: the agent orb loops through its states at a fixed 2 second step; texts SAP INTERVIEW - AI ENGINEER DEV EXPERT, INDUSTRY AI, Murilo Bellatini; next goes to the agenda
  - 0 Agenda: the 7 slides, one line each
  - 1 Problem statement: background, 03:11 to 03:14 timeline with the 4 alerts, 9 tools as 5 read, 3 act, 1 escalate, 5 deliverables, stubs fine, real LLM calls
  - 2 E2E demo: rollback_fails (escalation) in a modal with the published journey page, a dropdown for the 4 cases
  - 3 Architecture, "One loop. No framework.": the 4 interview questions, ReAct with Guard and Policy, a modal with 4 pill tabs (ReAct loop, Containers, Tools and sim, Deployment); the Containers diagram shows triggers, sim world data, write-back and the Pi that hosts the pages
  - 4 Assumptions and trade-offs: the old slide, unchanged ("Five choices, each with its cost.")
  - 5 IncidentReport: fields coloured by AI, harness or both, the clean case as the example, what is out of scope and why
  - 6 Quality and limitations: one tab per scenario (clean and rollback_fails in focus), 3 models, metrics, placeholders for [#115](https://github.com/murilobellatini/oncall-agent/issues/115) and [#108](https://github.com/murilobellatini/oncall-agent/issues/108); limitations [#125](https://github.com/murilobellatini/oncall-agent/issues/125) and [#126](https://github.com/murilobellatini/oncall-agent/issues/126)
  - 7 Next steps to production: build or buy, no vendor lock-in and licence leverage, [ADR 0012](https://github.com/murilobellatini/oncall-agent/blob/main/docs/adr/0012-build-a-small-loop-do-not-adopt.md), the proceed list, a PoC on one small server ([#127](https://github.com/murilobellatini/oncall-agent/issues/127))
- Every pending item links its issue; links to repo files stay; the README already links the deck
- Interaction: next reveals one chunk at a time (title, subtitle, then each row), back undoes one; icons only; about half the text; external links carry an arrow; a `loop` box on the demo flow; flat orange and blue report colours; injection and flaky_tools tabs TBD
- Round 3: size hierarchy on the landing, alerts grouped in the 03:14 card, one-line labels, the journey only in a 4-tab modal, one button style, and the model shown on the journey report (small change in `journey/page.py`, also for [#115](https://github.com/murilobellatini/oncall-agent/issues/115))
- No sound, no toggle; every number comes from `deck-data.js`, never typed

**Out of scope:** the benchmark itself ([#115](https://github.com/murilobellatini/oncall-agent/issues/115)), real server access ([#125](https://github.com/murilobellatini/oncall-agent/issues/125)), the wider benchmark ([#126](https://github.com/murilobellatini/oncall-agent/issues/126)), the PoC ([#127](https://github.com/murilobellatini/oncall-agent/issues/127)); new agent behaviour.

## Tasks

- [x] Mock for the owner to approve (published)
- [x] Tests first in `tests/unit/test_one_deck.py`
- [x] Rebuild `docs/site/deck.html`, `deck.js`, `deck.css`, `deck-data.js`
- [x] Add the Pi hosting to `c4-containers.svg` (`scripts/make_diagrams.py`)
- [x] Bump `VERSION` to 0.66.0, `CHANGELOG.md`, AC names its test

## Spec

Criteria AC-DV1.1 to AC-DV8.7 in [SPEC-v0.66.0](SPEC-v0.66.0.md). Same issue and version as this PRD.

## Acceptance

All criteria pass; the owner walks the deck once as the interview would, opens the demo modal and switches cases (the checks on #110).

## Evidence

Filled at release: tests, `python scripts/check_slides.py docs/site/deck.html`, the [deck](https://muriloapps.dpdns.org/downloads/oncall-agent/).
