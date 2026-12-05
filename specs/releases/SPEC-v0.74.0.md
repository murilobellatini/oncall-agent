---
type: Spec
title: SPEC v0.74.0 One report page
release: v0.74.0
version: 0.74.0
issue: 107
prd: PRD-v0.74.0.md
status: done
---
# SPEC v0.74.0: One report page

**Issue:** [#107](https://github.com/murilobellatini/oncall-agent/issues/107) | **Version:** 0.74.0 | **PRD:** [PRD-v0.74.0](PRD-v0.74.0.md)

## Design

The journey page is the only report page. The old views are deleted; `run.py` writes `report.json` and `report.html`. Helpers the journey still uses move to `journey/facts.py`.

**Deleted:** `report/web.py`, `markdown.py`, `view.py`, `glance.py`, `css.py`, `icons.py`, `export.py`, `page.py`, and `tests/unit/test_visual_report.py`.

**Kept:** `report/schema.py`, `limits.py`, `render.py`, `steps.py`, `term.py`, `palette.py`; the journey chat, issue and email pages; the path `journey/<case>/report.html`.

## Acceptance criteria

- **AC-OR1** Given the repo, when searched, then the 8 deleted modules and their tests are gone and no import of them remains. *Test: `unit/test_one_report`*
- **AC-OR2** Given `run.py` with the offline script, when run, then the run folder holds `report.json` and the journey `report.html`, and no other report view. *Test: `unit/test_one_report`*
- **AC-OR3** Given every case, when rendered, then the journey files are written and `case_problems` is empty. *Test: `unit/test_one_report`*
- **AC-OR4** Given the schema, when serialised, then `IncidentReport` is unchanged and `render()` still prints the plain-text report. *Test: `unit/test_one_report`*
- **AC-OR5** Final validation: `scripts/dev.sh test` and `scripts/dev.sh check` are green; the journeys render. *Test: manual (checked at close)*

## Tasks

- [x] Tests first
- [x] Code
- [x] Bump `VERSION`, `CHANGELOG.md`, ACs name their tests
