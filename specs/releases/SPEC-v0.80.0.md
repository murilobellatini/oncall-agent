---
type: Spec
title: SPEC v0.80.0 Deck links and footer
release: v0.80.0
version: 0.80.0
issue: 150
prd: PRD-v0.80.0.md
status: in-progress
---
# SPEC v0.80.0: Deck links and footer

**Issues:** [#150](https://github.com/murilobellatini/oncall-agent/issues/150), [#168](https://github.com/murilobellatini/oncall-agent/issues/168) (bundled) | **Version:** 0.80.0 | **PRD:** [PRD-v0.80.0](PRD-v0.80.0.md)

Recommended model: Sonnet.

## Cause

`scripts/ci/publish_pi.sh` copied `build/journey` only when it existed, and `rsync --delete` removes whatever the stage lacks. The run pages come from `scripts/dev.sh journey --runs`, so a publish from a folder without that build left no `journey/runs/...` pages.

## Test strategy

The release check runs the workflow line in bash with fake values. Unit tests render the saved runs into a temp folder and map every deck link to a file; one reads the footer from `deck.html`. A browser test (local) presses the footer button. No network, no cost, no live model.

## Acceptance criteria

### DL1 Report links resolve
- **AC-DL1.1** Given the `page` URLs of `deck-data.js` and the sample report, when the journey build renders the saved runs, then each URL maps to a file it produced. *Test: `unit/test_deck_links`*
- **AC-DL1.2** Given the publish script, then it renders the journey pages into its stage before it copies to the site. *Test: `unit/test_deck_links`*

### DL2 Footer links
- **AC-DL2.1** Given the deck, then the footer holds the Table of contents button and the GitHub link, and no slide has either. *Test: `unit/test_deck_links`*
- **AC-DL2.2** Given any of the five slides, when the footer button is pressed, then the agenda opens with all items shown. *Test: `manual`, browser test `e2e/test_deck` runs locally*
- **AC-DL2.3** Given the slides, then each is inside its budget. *Test: `unit/test_slides_digestible`*

### SK1 Skipped versions (#168)
- **AC-SK1.1** Given a tag and the VERSION at its commit, when step 4 of `release.yml` runs, then it passes when VERSION is equal or higher and fails when it is lower. *Test: `unit/test_release_workflows`*

## Tasks

- [x] Tests first
- [x] Publish script, footer, `VERSION` 0.80.0, `CHANGELOG.md`

## Evidence

`tests/unit/test_deck_links.py`, `tests/e2e/test_deck.py`.
