---
type: PRD
title: PRD v0.54.0 Deck: report and why
release: v0.54.0
version: 0.54.0
issue: 89
spec: SPEC-v0.54.0.md
status: draft
backfilled: false
---
# PRD v0.54.0: Deck: report and why

**Issue:** [#89](https://github.com/murilobellatini/oncall-agent/issues/89) | **Version:** 0.54.0 | **SPEC:** [SPEC-v0.54.0](SPEC-v0.54.0.md)

**Problem:** the deck answers "why does the report hold what it holds" with one diagram. It does not show the report, the chat message and the issue, names no source of the ideas, and links none of the live cases.
**Goal:** in 3 clicks from the deck the reader opens the chat, report and issue of every case (4 of 4 linked), reads why each part is there, and sees the competitors and the ADR; the deck stays at 7 slides, inside the budget.

## Scope

- Slide 5 "IncidentReport" shows the journey (chat, report, issue), why the report holds root cause, actions, escalation reason and reasoning per step, and the sources (competitors, [ADR 0014](../../docs/adr/0014-incident-report-journey.md))
- Links to the live mock on the Pi and to every case; the CLI command and the hint to run other cases
- Slide 1 links the journey from its Report step

**Out of scope:** a new slide (the deck keeps 7); changes to the report, chat or issue ([#76](https://github.com/murilobellatini/oncall-agent/issues/76), built); competitor names inside the report.

## Tasks

- [ ] Tests first
- [ ] Slide 5 and slide 1, case links from `deck-data.js`
- [ ] Bump `VERSION` to 0.54.0, `CHANGELOG.md`

## Spec

Criteria AC-RD1 to AC-RD7 in [SPEC-v0.54.0](SPEC-v0.54.0.md).

## Acceptance

All criteria pass; the owner reads the slide on the [deck](https://muriloapps.dpdns.org/downloads/oncall-agent/deck.html) and steps out of it into the mocks.

## Evidence

Filled at release: tests, `python scripts/check_slides.py docs/site/deck.html`, the deck link.
