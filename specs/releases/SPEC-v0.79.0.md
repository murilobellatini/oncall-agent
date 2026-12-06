---
type: Spec
title: SPEC v0.79.0 Deck in a consulting style
release: v0.79.0
version: 0.79.0
issue: 150
prd: PRD-v0.79.0.md
status: in-progress
---
# SPEC v0.79.0: Deck in a consulting style

**Issue:** [#150](https://github.com/murilobellatini/oncall-agent/issues/150) | **Version:** 0.79.0 | **PRD:** [PRD-v0.79.0](PRD-v0.79.0.md)

Recommended model: Sonnet (markup, styles and tests, no new design).

## Mock

The owner-approved clickable mock (private page): [mock](https://claude.ai/artifact/VU2XTm3TTY1o6TDwkwmmNw). The deck keeps its own tokens and components. Differences, on purpose: no "Mock, not final" tag, no checklist slide, no "Source:" footers (their chips sit in the body); the Assumptions and Trade-offs tiles open slide 4 and IncidentReport opens slide 5 instead of mock modals; "Open the architecture" has no arrow because it opens a modal, as today; row order on slide 1 is Case, Expected agent behavior, Tools and the three row headers have no subtitle (owner changes, the removed texts are listed in the before list).

## Test strategy

Unit tests read `deck.html`, `deck.js` and `deck-data.js` as text; a before list from main (`tests/fixtures/deck_before_150.json`) proves nothing is lost. Browser tests (Playwright, Chromium, run locally, skipped on pull requests) open the modals and collect every link. Screenshots at 1280x720 are compared with the mock. No network, no cost.

## Acceptance criteria

### CS1 Nothing is lost
- **AC-CS1.1** Given the list of every text and link of the five slides on main (v0.78.0), when the new deck is read (slide, tooltip, glossary or modal), then each one is still reachable; the few reworded ones are mapped in the fixture. *Test: `unit/test_deck_consulting`*

### CS2 Every link works
- **AC-CS2.1** Given every link of the five slides and of all their modals, when checked, then repo files exist, issues are #125 #126 #127 #147 #148, external hosts are github.com/murilobellatini/oncall-agent or muriloapps.dpdns.org, and each run report belongs to a saved run. *Test: `unit/test_deck_consulting`*
- **AC-CS2.2** Given a link that leaves a slide, then it has the upper-right arrow, opens in a new tab with noopener; buttons, tiles and tabs have none. *Test: `unit/test_deck_consulting`*

### CS3 Open the architecture
- **AC-CS3.1** Given the Open the architecture button, when pressed, then the same four-tab architecture modal opens as before (the Architecture tile opens it too). *Test: `unit/test_deck_consulting`*

### CS4 Problem statement
- **AC-CS4.1** Given slide 1, then three labelled rows show in the order Case, Expected agent behavior, Tools, with the header only (the subtitles What happens, Five steps and 9 in total are removed on purpose, listed under "removed" in the before list); Investigate, Root cause and Take action form a loop with a return arrow and "repeats until resolved or paged", and Escalate and Report are the exit. *Test: `unit/test_deck_consulting`*

### CS5 Architecture house
- **AC-CS5.1** Given slide 3, then four icon tiles (no digits) sit on top, a full-width Agent row holds the Think, Act, Observe loop and the Stop exit, and the Harness foundation holds Guard and Policy with their files. *Test: `unit/test_deck_consulting`*

### CS6 IncidentReport
- **AC-CS6.1** Given slide 5, then 17 field names show one per row in two lists of equal row height, the meaning of each is a tooltip taken from report-schema.md, and the harness adds or clamps marker stays. *Test: `unit/test_deck_consulting`*
- **AC-CS6.2** Given the Fields we dropped modal, then ruled_out and residual_risk show and link to #147; Clean case example and Out of scope are modals. *Test: `unit/test_deck_consulting`*

### CS7 Quality
- **AC-CS7.1** Given the quality slide, then every number is computed from the saved runs (D.rows) and the benchmark summary, the gate is status, cause, actions, unsafe and page as in compare.py, and none is typed in the page. *Test: `unit/test_deck_consulting`*
- **AC-CS7.2** Given the case tabs, then All cases, clean and rollback_fails switch the numbers, and injection and flaky_tools are TBD with a #148 chip in the pill. *Test: `unit/test_deck_consulting`*
- **AC-CS7.3** Given View full table, then the modal has the same tabs, collapsible model rows, per-check pills on one line, a dotted gate box, run report links, and Cases and How each number is computed start collapsed. *Test: `unit/test_deck_consulting`*

### CS8 Next steps
- **AC-CS8.1** Given slide 7, then four equal stage cards show one short line each, the detail is in tooltips, #127, #125 and ADR 0012 stay linked, and there is no Why button. *Test: `unit/test_deck_consulting`*

### CS9 Tooltips
- **AC-CS9.1** Given a tooltip key on the five slides or in the script, then it exists in the glossary built by make_deck.py. *Test: `unit/test_deck_consulting`*

### CS10 Budget
- **AC-CS10.1** Given slides 1, 3, 5, 6 and 7, then each is marked data-dense and inside its budget (scripts/deck/check_slides.py). *Test: `unit/test_slides_digestible`*

## Tasks

- [x] Tests first
- [x] Five slides in `deck.html`, `deck.css`, `deck.js`; tooltips in `scripts/deck/make_deck.py`
- [x] `VERSION` 0.79.0, `CHANGELOG.md`, ACs name their tests

## Evidence

`tests/unit/test_deck_consulting.py` (13 tests), `tests/e2e/test_deck.py` (browser), `scripts/checks/check_links.py` on the PR body.
