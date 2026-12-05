---
type: PRD
title: PRD v0.74.0 One report page
release: v0.74.0
version: 0.74.0
issue: 107
spec: SPEC-v0.74.0.md
status: done
backfilled: false
---
# PRD v0.74.0: One report page

**Issue:** [#107](https://github.com/murilobellatini/oncall-agent/issues/107) | **Version:** 0.74.0 | **SPEC:** [SPEC-v0.74.0](SPEC-v0.74.0.md)

**Problem:** one report is drawn twice: old HTML, Markdown and card views in `report/`, and the journey page.
**Goal:** one report page, the journey one. `run.py` writes only `report.json` and `report.html`.

## Scope

- Delete the old views in `src/incident_agent/report/` and their tests.
- `run.py` writes the journey `report.html` and `report.json`.

**Out of scope:** the chat, issue and email pages, the deck (#110), other removals (#109), any report field change.

## Tasks

- [x] Tests first: one report page, no old views
- [x] Delete the old views and their tests, point `run.py` at the journey page
- [x] `VERSION` 0.74.0, `CHANGELOG.md`, ACs name their tests

## Acceptance

One report page exists, the journey one, and the journeys still work (owner).
