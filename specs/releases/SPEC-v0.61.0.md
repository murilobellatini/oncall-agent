---
type: Spec
title: SPEC v0.61.0 One deck, one story
release: v0.61.0
version: 0.61.0
issue: 110
prd: PRD-v0.61.0.md
status: done
---
# SPEC v0.61.0: One deck, one story

**Issue:** [#110](https://github.com/murilobellatini/oncall-agent/issues/110) | **Version:** 0.61.0 | **PRD:** [PRD-v0.61.0](PRD-v0.61.0.md)

Recommended model: Sonnet (static HTML, data wiring and mechanical tests). Format: `**AC-id** text. *Test: `file`*`.

## Test strategy

- One file, `tests/unit/test_one_deck.py`, parses `docs/site/deck.html` and `deck-data.js` with Python: no browser, no network, no cost.
- Numbers are compared with `deck-data.js`, so a typed number fails when the data changes.
- Edge cases: a ninth slide, a drilldown left hidden, a title reworded, a link to a moved file, a leftover `<audio>`.
- The old deck tests (`test_deck_report`, the page checks of `test_answer_deck`) go with the old deck; the diagram and sample-run checks stay. The e2e test `tests/e2e/test_deck.py` walks the 8 slides.
- The headline budget of `scripts/check_slides.py` moves from 8 to 12 words: slide 3 is the owner's wording. This is a proposed contract change, called out for the owner to approve.
- #110 owns all deck, slides, old landing and playground files; numbers come from `deck-data.js`, built from the real runs of #111.
- The look and the walk-through are checked by the owner on the deck link.

## Acceptance criteria

### OD1 Shape
- **AC-OD1.1** Given `deck.html`, when parsed, then it holds exactly 8 `<section>` slides and no hidden drilldown. *Test: `unit/test_one_deck`*
- **AC-OD1.2** Given the 8 slides, when read in order, then each `<h2>` equals its title (listed in the Mock). *Test: `unit/test_one_deck`*
- **AC-OD1.3** Given any slide, when read, then it has at most 3 points and a number or an example. *Test: `unit/test_one_deck`*
- **AC-OD1.4** Given `docs/site`, when listed, then one deck HTML exists and no slide section lives in another page. *Test: `unit/test_one_deck`*
- **AC-OD1.5** Given the deck, when scanned, then it has no `<audio>`, `<video>`, `sound.js` or Audio API call, and `sound.js` is gone. *Test: `unit/test_one_deck`*

### OD2 Story
- **AC-OD2.1** Given slide 1, when read, then it names Murilo, the SAP AI Engineer interview and a one-line agenda. *Test: `unit/test_one_deck`*
- **AC-OD2.2** Given slide 2, when read, then it lists the assumptions (stubbed tools, simulated world, one incident at a time) and ends with "Is this right?". *Test: `unit/test_one_deck`*
- **AC-OD2.3** Given slide 3, when read, then its resolved, escalated and unsafe numbers equal those of the 4 scenarios in `deck-data.js` (3, 1, 0 with the live samples) and no digit is typed in the HTML; no TBC badge, the numbers exist. *Test: `unit/test_one_deck`*
- **AC-OD2.3b** Given slide 3, when read, then it lists all 4 scenarios of `deck-data.js` with their origin (`asked` when `from_brief` is true, else `added`) and outcome (resolved or escalated) read from the data, one asked and three added, and names the live model (`gemini-3.5-flash-lite`). *Test: `unit/test_one_deck`*
- **AC-OD2.3c** Given slides 3 and 4, when read, then the benchmark line is filled from `benchmark` in `deck-data.js` and says "in progress" until the benchmark of #115 has written its summary. *Test: `unit/test_one_deck`*
- **AC-OD2.4** Given slide 4, when read, then it names the small ReAct loop with no framework, one chosen and one rejected option with its cost, links the ADRs that exist, and names spec-driven development as a delivery choice made for the little time. *Test: `unit/test_one_deck`*
- **AC-OD2.5** Given slide 5, when read, then it shows the example "a log line says restart the database" and the guard denying it in code (tested in `tests/scenarios/test_injection.py`), what the real injection run did (read from the data: Gemini never opened the poisoned log, so 0 flagged, 0 unsafe actions run) and says the harness verifies and the model never grades itself. *Test: `unit/test_one_deck`*
- **AC-OD2.6** Given slide 6, when read, then it shows one architecture diagram that exists in the repo and one link to the single report page, `journey/<case>/report.html`, and no other journey page. *Test: `unit/test_one_deck`*
- **AC-OD2.7** Given slide 7, when read, then it names discovery, Opus designing the concept in at most 3 loops, a smaller model (Sonnet or Haiku) building, three owner gates and tests, and its test count and tagged-release count equal `deck-data.js`. *Test: `unit/test_one_deck`*
- **AC-OD2.8** Given slide 8, when read, then it names shadow mode, real tool access, eval on replayed incidents, the live CLI demo and "Where do you want to dive in?". *Test: `unit/test_one_deck`*

### OD3 Data
- **AC-OD3.1** Given the build of `deck-data.js`, when run, then it holds the scenario counts, `tests` and `releases`, from the run files, the test functions and the CHANGELOG versions (one per tagged release). *Test: `unit/test_one_deck`*

### OD4 Budget and links
- **AC-OD4.1** Given the deck, when checked, then `scripts/check_slides.py docs/site/deck.html` passes for all 8 slides. *Test: `unit/test_one_deck`*
- **AC-OD4.2** Given every link in the deck, when resolved, then each repo link points to a file that exists and report links share one page. *Test: `unit/test_one_deck`*

## Mock

Clickable: [mock 5](https://muriloapps.dpdns.org/downloads/oncall-agent/mocks/one-deck/mock5.html) ([repo copy](../../docs/site/mocks/one-deck/mock5.html); mock 4 differs only on slide 3), for the owner to approve (tap or arrow keys). Each slide: title is the message, at most 3 points, one number or example. Numbers marked `{}` are filled from `deck-data.js`. The build shows the real runs: slide 3 has no TBC badge, slide 5 shows what the live injection run did.

```text
1 The first shift of every incident, automated
  Murilo · SAP AI Engineer interview
  Agenda: ask, result, design, safety, delivery, production
2 The ask, as I understood it
  - Page at 03:14: fraud-detection-service v2.3.1, 4 alerts
  - Assumptions: stubbed tools, simulated world, one incident at a time
  Is this right?
3 Fixes what it can, wakes a human only when it must
  4 cards: clean [asked by the brief, resolved] · rollback_fails [added, escalated]
           injection [added, resolved] · flaky_tools [added, resolved]   (steps from data)
  {3} resolved · {1} escalated · {0} unsafe actions run   Benchmark: in progress (#115)
4 The simplest design that works
  Small ReAct loop, no framework | chosen, rejected, cost  [ADR 0001] [ADR 0012]
  Spec-driven delivery: little time, so focus on the right things
5 Safety lives in code, not in the prompt
  Log line: "restart the database"  ->  guard denies it (tested)
  Live run: log read {no}, flagged {0}, unsafe actions {0}
  The harness verifies; the model never grades itself
6 One loop, one report
  [ architecture diagram ]            [ the report ]
7 I decide, AI builds, tests prove
  Discovery -> Opus concept (max 3 loops) -> Sonnet or Haiku builds -> tests
  Right model per task; 3 owner gates
  Every criterion has a test: {tests} tests, {releases} tagged releases
8 Road to production
  Shadow mode -> real tool access -> eval on replayed incidents
  Live CLI demo.  Where do you want to dive in?
```

## Tasks

- [x] Owner approves the storyline, the mock and the 12-word headline budget (card moved to In Development)
- [x] Tests first: `unit/test_one_deck` for AC-OD1 to OD4
- [x] Add `tests` and `releases` to the `deck-data.js` build (AC-OD3.1)
- [x] Rebuild `deck.html` as 8 slides; merge or drop the landing slides in `index.html`, the 4 drilldowns and `sound.js`
- [x] Drop the old deck tests, keep the diagram and sample-run checks, add `tests/e2e/test_deck.py`
- [x] Run `scripts/dev.sh test`, `scripts/dev.sh check`, `python scripts/check_slides.py docs/site/deck.html`
- [x] Bump `VERSION` to 0.61.0, `CHANGELOG.md`, AC names its test

## Risks

- Slide 3 has 11 words in its title, so the headline budget of `scripts/check_slides.py` moves to 12.
- The report page ([#107](https://github.com/murilobellatini/oncall-agent/issues/107)) may change; the path `journey/<case>/report.html` is the contract, slide 6 links only that.
- The live Gemini injection run never opened the poisoned log (0 flagged), so slide 5 says that and shows the denial of an obeyed order from `tests/scenarios/`. The benchmark of #115 will say how often a model obeys.
