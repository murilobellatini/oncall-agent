---
type: Spec
title: SPEC v0.54.0 Deck: report and why
release: v0.54.0
version: 0.54.0
issue: 89
prd: PRD-v0.54.0.md
status: draft
---
# SPEC v0.54.0: Deck: report and why

**Issue:** [#89](https://github.com/murilobellatini/oncall-agent/issues/89) | **Version:** 0.54.0 | **PRD:** [PRD-v0.54.0](PRD-v0.54.0.md)

Recommended model: Sonnet (one slide, a few links and mechanical tests).

Slide 5 of the [deck](../../docs/site/deck.html) presents the idea at a high level and sends the reader out to the live mocks of [#76](https://github.com/murilobellatini/oncall-agent/issues/76). The deck keeps 7 slides (`test_deck_has_seven_slides_and_four_drilldowns`), so no slide is added. Format: `**AC-id** text. *Test: `file`*`.

## Test strategy

- Unit tests read `docs/site/deck.html` and `deck-data.js` as text: no browser, no network, no cost.
- The case list comes from the committed samples plus `scenarios()`, as in `dev.sh journey`, so a new case fails the test until the slide links it.
- Links to the Pi are checked by shape here; `scripts/check_links.py` and the owner check that they resolve.
- Edge cases: a case without a published report, a link to a repo file that moved, a slide one word over the budget.
- The look is checked by the owner on the deck link.

## Acceptance criteria

### RD Report slide
- **AC-RD1** Given slide 5, when read, then it shows the three steps chat message, report, follow-up issue in order, each linking the matching page on the Pi. Superseded by the one deck (v0.61.0). *Test: `unit/test_one_deck`*
- **AC-RD2** Given slide 5, when read, then one line each says why the report holds root cause, actions, escalation reason and reasoning per step, and it links `docs/reference/report-schema.md`. Superseded by the one deck (v0.61.0). *Test: `unit/test_one_deck`*
- **AC-RD3** Given slide 5, when read, then it names the competitors drawn from (AWS DevOps Agent, incident.io, Datadog Bits AI SRE, PagerDuty) and links ADR 0014 and the landscape note; given a published report, then it names none of them. Superseded by the one deck (v0.61.0). *Test: `unit/test_one_deck`*
- **AC-RD4** Given the case list (committed samples and `scenarios()`), when the deck is built, then every case has a link to its live report, filled from `deck-data.js`, and a case with no link fails. Superseded by the one deck (v0.61.0). *Test: `unit/test_one_deck`*
- **AC-RD5** Given slide 5, when read, then it shows `scripts/dev.sh journey` and the hint to run other cases, equal to `HINT` in `journey/cli.py`, and says `--help` explains how. Superseded by the one deck (v0.61.0). *Test: `unit/test_one_deck`*
- **AC-RD6** Given slide 1, when read, then its Report step links the journey (the chat page of the first case). Superseded by the one deck (v0.61.0). *Test: `unit/test_one_deck`*

### RB Budget
- **AC-RD7** Given the deck, when checked, then it still holds 7 slides, one per question, no personal data, every link resolves, and `python scripts/check_slides.py docs/site/deck.html` passes (55 words, 4 chips, 1 image, 8 headline words). *Test: `unit/test_slides_digestible`, `unit/test_answer_deck`*

## Mock

Slide 5 stays inside the budget, so the page links out instead of holding the detail. Static text is 55 words at most; case links are filled by `deck.js`.

```text
5 · IncidentReport                           Architect: Why does the report hold what it holds?
Chat, report, issue. One run, three views.
[ Chat message ] -> [ Report ] -> [ Issue ]            (each opens the live page)
- Root cause: so a human acts in 10 seconds.
- Actions: what was tried and what it did.
- Reason to escalate: why a human is paged.
- Reasoning per step: so the work can be checked.
Ideas from AWS DevOps Agent, incident.io, Datadog, PagerDuty.
Cases: clean · rollback_fails · injection · flaky_tools      (links, filled by script)
$ scripts/dev.sh journey      run another case: scripts/dev.sh journey <case> [--live]
[Live mock] [ADR 0014] [Schema why] [Competitors]
```

## Tasks

- [x] Tests first: `unit/test_one_deck` (replaces test_deck_report), budget tests stay green
- [x] Rebuild slide 5 in `docs/site/deck.html`; case links from `deck-data.js` through `deck.js`
- [x] Slide 1: Report step links the journey
- [x] Run `scripts/dev.sh test`, `scripts/dev.sh check`, `python scripts/check_slides.py docs/site/deck.html`
- [x] Bump `VERSION` to 0.54.0, `CHANGELOG.md`, AC names its test

## Risks

- The 55-word budget is tight for four reasons, a source line and a command; if it fails, the "why" lines shrink to keywords and the schema doc carries the sentence.
- Pi links break if a case is not published; `dev.sh journey --publish` runs before the owner check.
