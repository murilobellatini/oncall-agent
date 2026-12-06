---
type: PRD
title: PRD v0.80.0 Deck links and footer
release: v0.80.0
version: 0.80.0
issue: 150
spec: SPEC-v0.80.0.md
status: in-progress
---
# PRD v0.80.0: Deck links and footer

**Issue:** [#150](https://github.com/murilobellatini/oncall-agent/issues/150) | **Version:** 0.80.0 | **SPEC:** [SPEC-v0.80.0](SPEC-v0.80.0.md)

**Problem:** the run report links of the quality slide return 404 on the Pi site, and the Table of contents and code links sit inside five slides.
**Goal:** every report link opens after a publish, and the contents button and the GitHub link are in the footer on every slide.

## Scope

- The publish script renders the journey and run pages itself, so a publish from any folder keeps them
- Table of contents button and GitHub link in the footer, removed from the slides
- Bundled from #168: the release check accepts equal or higher `VERSION`, so main CI is green again

**Out of scope:** publishing the deck (the owner runs it).

## Tasks

- [x] Test first: `tests/unit/test_deck_links.py`
- [x] `scripts/ci/publish_pi.sh`, footer in `deck.html` and `deck.css`
- [x] `VERSION` 0.80.0, `CHANGELOG.md`

## Spec

Criteria DL1, DL2 and SK1 in [SPEC-v0.80.0](SPEC-v0.80.0.md).

## Acceptance

Open a run report and the footer after the publish: [published deck](https://muriloapps.dpdns.org/downloads/oncall-agent/deck.html) (owner).

## Evidence

`tests/unit/test_deck_links.py`, `tests/e2e/test_deck.py`.
