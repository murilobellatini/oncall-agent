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

**Problem:** one report is drawn by two HTML renderers, a Markdown view and a page card preview, and the journey spreads chat, issue and email over four more files. Deck, docs and the Pi must stay in step with all of them.
**Goal:** a run leaves three things: logs, the IncidentReport JSON and one HTML page, `report.html`. Chat, issue, email and page become sections of it. 8 report modules and the journey Markdown view deleted, 3 page stylesheets merged into `report.css`, one link target everywhere.

## Scope

- One renderer, the journey one, with four tabs on one page: Chat, Report, Issue, Email. Built from report fields only.
- Delete the old renderer, the Markdown views and the page card; keep the JSON schema and the plain-text final report.
- Keep the path `journey/<case>/report.html` (deck links). Deck, guide, README, `dev.sh journey` and `run.py` point to that file.
- Assignment items A1 to A9 and the checks in `journey/checks.py` keep passing.

**Out of scope:** the deck itself ([#110](https://github.com/murilobellatini/oncall-agent/issues/110)), removing non-core code ([#109](https://github.com/murilobellatini/oncall-agent/issues/109)), any change of report fields or limits, the historical mock in `docs/site/mocks/journey/`.

## Tasks

- [ ] Tests first in `tests/unit/test_one_report.py`, fix the journey tests
- [ ] Merge chat, issue and mail into sections of `journey/page.py`, one stylesheet
- [ ] Delete the old renderer, Markdown views and page card
- [ ] Point `run.py`, `journey/cli.py`, `dev.sh`, README, guide and run-it-yourself at `report.html`
- [ ] `VERSION` 0.63.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-OR1 to AC-OR10 in [SPEC-v0.63.0](SPEC-v0.63.0.md). Effort: about 1 day.

## Acceptance

You open one page and find chat, report, issue and email in it (owner), and `src/incident_agent/report/` is slimmer.

## Evidence

Filled at release: tests and CI run.
