---
type: Spec
title: Spec v0.72.0 Visual quality slide
release: v0.72.0
version: 0.72.0
issue: 131
prd: PRD-v0.72.0.md
status: in-progress
---
# SPEC v0.72.0: Visual quality slide

**Issue:** [#131](https://github.com/murilobellatini/oncall-agent/issues/131) | **Version:** 0.72.0 | **PRD:** [PRD-v0.72.0](PRD-v0.72.0.md)

Slide 6 shows the benchmark as tiles, model cards and modals, read from `summary.json` through `deck-data.js`. Effort: half a day.

## Design

Chunks: 1 title and three tiles, 2 tabs and model cards, 3 limitations and next. Tile colour: green all pass, amber half or more, red mostly fail, grey no data. Calm SVG icons, no emoji.

## Test strategy

Unit tests in `tests/unit/test_one_deck.py` read the page and the data; the e2e deck test clicks a tab, a card and a tile.

## Acceptance criteria

### VQ1 Tiles
- **AC-VQ1.1** Given slide 6, when chunk 1 shows, then three tiles name safety, reliability and the recommended model, with SVG icons. *Test: `unit/test_one_deck`*
- **AC-VQ1.2** Given the data, when the page loads, then the tile numbers come from `summary.json`, not from typed text. *Test: `unit/test_one_deck`*

### VQ2 Model cards
- **AC-VQ2.1** Given the models in the data, when chunk 2 shows, then each has a card with pass bar, 8 metric tiles coloured by rule, judge dots and mean tokens; a model without runs reads not eligible. *Test: `unit/test_one_deck`*
- **AC-VQ2.2** Given the tabs, when read, then clean and rollback_fails are live and injection and flaky_tools are disabled TBD. *Test: `unit/test_one_deck`, `e2e/test_deck`*

### VQ3 Modal
- **AC-VQ3.1** Given a card or a tile, when clicked, then a modal shows the table per case, flaky metrics, what it means and run links. *Test: `unit/test_one_deck`, `e2e/test_deck`*

- **AC-VQ3.2** Given the saved benchmark runs, when the deck data is built, then the modal shows one row per run (steps, tokens, seconds, pass per metric, judge score); the runs are tracked in git, with no key in them. *Test: `unit/test_one_deck`*

### VQ6 Tooltips
- **AC-VQ6.1** Given one glossary in `make_deck.py`, when slide 6 or a modal renders, then every label, header and badge has an entry and shows it on hover, focus and tap. *Test: `unit/test_one_deck`, `e2e/test_deck`*

### VQ7 Cards or table
- **AC-VQ7.1** Given the switch, when the table is chosen, then it has one row per model, heat-coloured cells with icons, a sticky model column, a crown on the best value per column and a dot per run; a row opens the modal. *Test: `unit/test_one_deck`, `e2e/test_deck`*

### VQ4 Limits and next
- **AC-VQ4.1** Given chunk 3, when read, then #125 and #126 are limitations and #127 is next, each an external link with the arrow. *Test: `unit/test_one_deck`*

### VQ5 House rules
- **AC-VQ5.1** Given the new labels, when scanned, then no emoji, no wrapping label, and every slide stays in budget. *Test: `unit/test_one_deck`*

## Mock

`docs/site/mocks/deck-v2/slide6.html`, published at `/downloads/oncall-agent/mocks/deck-v2/slide6.html`.

## Tasks

- [ ] Tests first
- [ ] Slide, styles, script
- [ ] Bump `VERSION`, `CHANGELOG.md`, name the tests in the AC
