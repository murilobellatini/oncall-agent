---
type: Spec
title: SPEC v0.63.0 One report page
release: v0.63.0
version: 0.63.0
issue: 107
prd: PRD-v0.63.0.md
status: draft
---
# SPEC v0.63.0: One report page

**Issue:** [#107](https://github.com/murilobellatini/oncall-agent/issues/107) | **Version:** 0.63.0 | **PRD:** [PRD-v0.63.0](PRD-v0.63.0.md)

Recommended model: Sonnet (templates and tests; A1 to A9 are checked by code).

## Design

Bare minimum, and it lands last, as the final tidy-up. The journey page (`journey/page.py`) is the only report page. The old views are deleted; nothing else changes.

**Deleted:** `src/incident_agent/report/` `web.py`, `markdown.py`, `view.py`, `glance.py`, `css.py`, `icons.py`, `export.py`, `page.py`, and the tests of them (for example `test_visual_report.py`). Anything the journey or deck still imports from them (for example `glance.words`) moves to `journey/facts.py` first.

**Changed:** `run.py` and `journey/cli.py` write the journey `report.html` plus `report.json`; `core/agent.py` and `world` drop the page card only if it used the deleted code; docs that name a deleted file.

**Kept as is:** `report/schema.py`, `limits.py`, `render.py`, `steps.py`, `term.py`, `palette.py`; `journey/checks.py`, the journey chat, issue and email pages, `panels.py`; the path `journey/<case>/report.html`; what the deck needs.

## Test strategy

Fakes only, no network, no cost. A short `unit/test_one_report` plus the existing journey tests; the final validation runs the real commands.

## Acceptance criteria

- **AC-OR1** Given the repo, when searched, then the 8 deleted modules and their tests are gone and no import of them remains. *Test: `unit/test_one_report`*
- **AC-OR2** Given `run.py` with the offline script, when run, then the run folder holds `report.json` and the journey `report.html`, and no other report view. *Test: `unit/test_one_report`*
- **AC-OR3** Given the CLI, when run for a case, then it writes `journey/<case>/report.html` and `report.json`; the chat, issue and email pages render as before. *Test: `unit/test_journey_cli`, `unit/test_journey_links`*
- **AC-OR4** Given the schema, when serialised, then `IncidentReport` is unchanged and `render()` still prints the plain-text report; `case_problems` is empty for every case. *Test: `unit/test_report`, `unit/test_journey_assignment`*
- **AC-OR5** Final validation, all true before this card is done: the deck runs fully; journeys render for every case; `scripts/dev.sh journey` works; `scripts/dev.sh test` and `scripts/dev.sh check` are green. *Test: the commands, run by hand and in CI*

## Risks

- Lands last: the deck, real runs, benchmark and CLI scenarios must be merged first, so no one imports a deleted view.
- A hidden import of a deleted module: the first task greps for it before deleting.
- `specs/SPEC.md` is at its 60 line cap; expect a trivial rebase conflict on its row.

## Tasks

- [ ] Tests first
- [ ] Code
- [ ] Bump `VERSION`, `CHANGELOG.md`, ACs name their tests
