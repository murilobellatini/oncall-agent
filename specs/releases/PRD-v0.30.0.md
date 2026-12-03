---
type: PRD
title: PRD v0.30.0 Visual incident report
release: v0.30.0
version: 0.30.0
issue: 76
spec: SPEC-v0.30.0.md
status: draft
backfilled: false
---
# PRD v0.30.0: Visual incident report

**Issue:** [#76](https://github.com/murilobellatini/oncall-agent/issues/76) | **Version:** 0.30.0 | **SPEC:** [SPEC-v0.30.0](SPEC-v0.30.0.md)

**Problem:** the report is a wall of plain text. A reader (an interviewer, or the person paged at night) cannot tell in seconds what happened, whether it is solved and what to do.
**Goal:** a report that reads in 10 seconds: one standalone HTML page and a Markdown view, both built by the harness from the finished report, and a page card for the simulated recipient with enough to act. Four metrics shown with their real sim values (for example payment-service p99 latency, baseline 480 ms, peak 2400 ms, SLO 600 ms).

## Scope

- Standalone HTML report and Markdown view, rendered only from the report fields; the model never writes HTML or styling
- Top briefing: status badge (RESOLVED green, ESCALATED red, as the harness already decides), culprit service, root cause category, confidence, the summary, a small metrics table (baseline, peak, SLO, after action)
- Three levels: briefing, bullets (action taken, verification, ruled out, residual risk, follow-ups), expandable step audit from the typed steps of #55
- One palette in one source (`report/palette.py`), reused by the deck: red failures, denied actions and ESCALATED; amber guard decisions; green success and RESOLVED; blue reasoning; violet action; grey observations
- A `metrics` field written by the harness (additive, old reports still load), so the table shows real numbers, not model claims
- The page card for the simulated recipient: incident id, team, reason, links to the report and the simulated endpoints, metrics snapshot, HTML preview

**Out of scope:** a mobile push card and a terminal (ANSI) view (later), a real pager, changing what the model writes, restyling the deck itself (#61 reuses the palette).

## Tasks

- [x] Tests first: `tests/unit/test_visual_report.py`
- [x] `report/palette.py`, one colour source reused by the deck
- [x] `metrics` field, set by the harness
- [x] HTML and Markdown renderers, step audit, page card
- [x] Save html and md next to the JSON in `run.py`
- [x] Bump `VERSION` to 0.30.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria V1 to V7 in [SPEC-v0.30.0](SPEC-v0.30.0.md). Same issue and version as this PRD. Mock: `specs/mocks/visual-report-rollback-fails.html`.

## Acceptance

All criteria in the SPEC pass in the traceability report. The owner checks the mock first, then the HTML of a real run reads in 10 seconds and the page card has all that is needed to act.

## Evidence

Filled at release: tests, CI run, links to release notes and traceability.
