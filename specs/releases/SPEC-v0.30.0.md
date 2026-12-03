---
type: Spec
title: SPEC v0.30.0 Visual incident report
release: v0.30.0
version: 0.30.0
issue: 76
prd: PRD-v0.30.0.md
status: draft
---
# SPEC v0.30.0: Visual incident report

**Issue:** [#76](https://github.com/murilobellatini/oncall-agent/issues/76) | **Version:** 0.30.0 | **PRD:** [PRD-v0.30.0](PRD-v0.30.0.md)

The harness renders the finished report as HTML and Markdown. Format: `**AC-id** text. *Test: `file`*`. Model: Sonnet.

## Test strategy

- Unit tests only, in `tests/unit/test_visual_report.py`: no network, no cost. Reports come from `ScriptedLLM` runs of the four scenarios and from `docs/sample-runs/`.
- Failure paths: a model value with HTML in it is escaped; an old report without `steps` or `metrics` still renders; a run that is not paged has no page card.
- Looks are checked by hand against the mock at close.

## Acceptance criteria

The HTML layout of V2.2, V2.4, V3.1 and V3.2 is replaced by the visual-first page of [SPEC-v0.34.0](SPEC-v0.34.0.md); the Markdown view keeps them.

### V1 One palette
- **AC-V1.1** Given `report/palette.py`, when read, then it holds one colour value per meaning (failure, guard, success, reasoning, action, observation) and maps each step type to a meaning: reasoning blue, action violet, observation grey, guard decision amber; a failed or denied step is red. *Test: `unit/test_visual_report`*
- **AC-V1.2** Given `docs/site/slides.css`, when its colour variables are compared with the palette, then `--ok`, `--warn`, `--bad`, `--acc`, `--vio` and `--mute` equal the palette values, so the deck and the report share one source of colours (#61 reuses it). *Test: `unit/test_visual_report`*
- **AC-V1.3** Given the report HTML, when read, then every colour is a CSS variable generated from the palette, with no other hex value. *Test: `unit/test_visual_report`*

### V2 Briefing
- **AC-V2.1** Given a report, when rendered, then the HTML is one standalone file: no script, no external link, no image file. *Test: `unit/test_visual_report`*
- **AC-V2.2** Given a RESOLVED and an ESCALATED report, when rendered, then the top shows the badge text equal to `status` (green for RESOLVED, red for ESCALATED), the culprit service, the root cause category, the confidence and the `summary`, all equal to the report fields, before any other section. *Test: `unit/test_visual_report`*
- **AC-V2.3** Given a model value with HTML in it (`<script>`), when rendered as HTML, then it is escaped. *Test: `unit/test_visual_report`*
- **AC-V2.4** Given a run, when rendered, then the metrics table has one row per alert metric with baseline, peak, SLO and after action equal to the report's `metrics`; a value over its SLO is red. *Test: `unit/test_visual_report`*

### V3 Detail levels
- **AC-V3.1** Given a report, when rendered, then bullets show action taken (each action with its outcome), verification (healthy or not, from `verified_healthy` and `meta.final_health_check`), ruled out, residual risk and follow-ups, each equal to its field, and "none" when empty. *Test: `unit/test_visual_report`*
- **AC-V3.2** Given a report with `steps`, when rendered, then a closed `<details>` lists every step in order with its type, category and text, coloured by the palette; failed steps (ERROR, BAD ARGUMENTS, verify healthy=False) and denied guard decisions are red. *Test: `unit/test_visual_report`*
- **AC-V3.3** Given an old report with no `steps` or `metrics`, when rendered, then it renders without a step audit or a table and does not fail. *Test: `unit/test_visual_report`*

### V4 Markdown view
- **AC-V4.1** Given a report, when rendered as Markdown, then it has the same values in the same order as the HTML (status, culprit, category, confidence, summary, metrics, bullets, steps), with no HTML tags. *Test: `unit/test_visual_report`*

### V5 Page to the recipient
- **AC-V5.1** Given an escalated report, when the page card is built, then it holds the incident id, team, page id, reason, the report link, the simulated endpoints, the metrics snapshot and the HTML preview (the briefing), each equal to the report fields. *Test: `unit/test_visual_report`*
- **AC-V5.2** Given a paged run, when it ends, then the card is on the recipient's page record in the sim world (`world.pages[0]["card"]`); a run that did not page has none. *Test: `unit/test_visual_report`*
- **AC-V5.3** Given the simulated endpoints in the card, when checked, then each is `sim://<tool>` for a read tool in the registry. *Test: `unit/test_visual_report`*

### V6 Harness only
- **AC-V6.1** Given `submit_report`, when its schema is read, then it has no HTML, style or colour field: the model writes none. *Test: `unit/test_visual_report`*
- **AC-V6.2** Given the four scenarios, when each report is rendered, then every summary, culprit, step text and follow-up of the report is in the HTML (no value is lost or made up). *Test: `unit/test_visual_report`*
- **AC-V6.3** Given `save_report`, when it runs, then it writes `.json`, `.html` and `.md` files with the same base name (the incident id, in a folder per run), the card's links resolve next to them, and `run.py` uses it. *Test: `unit/test_visual_report`*

### V7 Real metrics
- **AC-V7.1** Given a run, when the report is made, then `metrics` has the four alert metrics with baseline and peak from the sim data, the SLO, and the value after the last action (for example payment-service p99 latency: 480, 2400, 600). *Test: `unit/test_visual_report`*
- **AC-V7.2** Given the report, when its old fields are compared, then they are unchanged and `metrics` is only added. *Test: `unit/test_visual_report`*

## Mock

[specs/mocks/visual-report-rollback-fails.html](../mocks/visual-report-rollback-fails.html): the rollback-fails run with its real numbers (after action 1632.0, 2.56, 78.0, 79.6). The mock shortens the summary; the real page shows the report's own text.

## Design

- Files: `report/palette.py` (colours), `report/view.py` (what a page says, so both views agree), `report/web.py`, `report/markdown.py`, `report/page.py` (card), `report/export.py` (`save_report`). The `Agent` sets `metrics` and the card; `run.py` saves the files.
- Colour meanings follow #61: red failures, denied actions and ESCALATED; amber guard decisions; green success and RESOLVED; blue reasoning; grey observations; violet is the action circle already in the deck. Amber is not used for warnings.
- Open for the owner: the deck tile for an escalated run is amber today (`docs/site/deck.css`); under the shared rule it turns red, done in #61.

## Tasks

- [x] Tests first: `tests/unit/test_visual_report.py`
- [x] `report/palette.py`, `view.py`, `web.py`, `markdown.py`, `page.py`, `export.py`
- [x] `metrics` in `IncidentReport`, set in `core/agent.py`; card on the page record
- [x] `run.py` saves html and md
- [x] Bump `VERSION` to 0.30.0, `CHANGELOG.md`, ACs name their tests
