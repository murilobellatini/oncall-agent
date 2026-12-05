---
type: PRD
title: PRD v0.63.0 One report page
release: v0.63.0
version: 0.63.0
issue: 107
spec: SPEC-v0.63.0.md
status: draft
backfilled: false
---
# PRD v0.63.0: One report page

**Issue:** [#107](https://github.com/murilobellatini/oncall-agent/issues/107) | **Version:** 0.63.0 | **SPEC:** [SPEC-v0.63.0](SPEC-v0.63.0.md)

**Problem:** one report is drawn twice: an old set of HTML, Markdown and card views in `report/`, and the journey page. Two copies to keep in step.
**Goal:** one report page, the journey one. `run.py` and the CLI write only `report.html` plus `report.json`. Bare minimum, the final tidy-up: it lands last, after the deck, real runs, benchmark and CLI scenarios.

## Scope

- Delete the old duplicate views in `src/incident_agent/report/` (`web.py`, `markdown.py`, `view.py`, `glance.py`, `css.py`, `icons.py`, `export.py`, `page.py`) and their tests.
- `run.py` and the CLI write the journey `report.html` and `report.json`, nothing else.
- Keep: the JSON schema, the plain-text `render()`, the palette, `journey/checks.py`, the journey chat, issue and email pages as they are, the path `journey/<case>/report.html` (deck contract), and anything the deck needs.

**Out of scope:** merging chat, issue and email into one page, the deck ([#110](https://github.com/murilobellatini/oncall-agent/issues/110)), other removals ([#109](https://github.com/murilobellatini/oncall-agent/issues/109)), any change of report fields.

## Tasks

- [ ] Test first: one report page, no old views
- [ ] Delete the old views and their tests, point `run.py` and the CLI at the journey page
- [ ] Final validation (AC-OR5)
- [ ] `VERSION` 0.63.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-OR1 to AC-OR5 in [SPEC-v0.63.0](SPEC-v0.63.0.md). Effort: about half a day.

## Acceptance

One report page exists, the journey one, and the deck and every journey still work (owner).

## Evidence

Filled at release: tests and CI run.
