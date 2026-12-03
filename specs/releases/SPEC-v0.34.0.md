---
type: Spec
title: SPEC v0.34.0 Visual-first incident report
release: v0.34.0
version: 0.34.0
issue: 76
prd: PRD-v0.34.0.md
status: done
---
# SPEC v0.34.0: Visual-first incident report

**Issue:** [#76](https://github.com/murilobellatini/oncall-agent/issues/76) | **Version:** 0.34.0 | **PRD:** [PRD-v0.34.0](PRD-v0.34.0.md)

The HTML view of v0.30.0 is rebuilt to the approved mock. It replaces what AC-V2.2, V2.4 (HTML), V3.1 (HTML) and V3.2 said about the HTML layout; the Markdown view and all other V criteria stay. Format: `**AC-id** text. *Test: `file`*`.

## Test strategy

- Unit tests only, in `tests/unit/test_visual_report.py`: no network, no cost. Four scripted scenarios plus a made-up run with other words.
- Looks are checked by hand: `rollback_fails` and `clean` rendered and screenshotted.

## Acceptance criteria

- **AC-RV1.1** Given a report, when rendered, then the hero shows the status badge, the headline, one line built from the actions, the health check and the page, and one button per simulated endpoint plus the Markdown file. *Test: `unit/test_visual_report`*
- **AC-RV1.2** Given a report, when rendered, then four tiles follow in order: Cause, Impact, Agent did, Now, each from the report fields. *Test: `unit/test_visual_report`*
- **AC-RV1.3** Given follow-ups, when rendered, then Your next steps has one item each with priority, owner and a link button to a sim read tool. *Test: `unit/test_visual_report`*
- **AC-RV1.4** Given the page, when its links are read, then each is `sim://<read tool>` or the report's own `.md` file. *Test: `unit/test_visual_report`*
- **AC-RV1.5** Given the metrics, when rendered, then each bar uses the sim baseline, peak and SLO, with the limit at SLO over the larger value. *Test: `unit/test_visual_report`*
- **AC-RV1.6** Given a report, when rendered, then Evidence, Ruled out and All steps are closed sections holding every item. *Test: `unit/test_visual_report`*
- **AC-RV1.7** Given a made-up run, when rendered, then the page shows its own words, none of the mock's, and uses SVG icons, no emoji. *Test: `unit/test_visual_report`*
- **AC-RV1.8** Given a resolved run the hero is green; given an old report without metrics there are no bars. *Test: `unit/test_visual_report`*

## Design

- `report/glance.py` derives the first screen as data; `web.py` renders it; `css.py` and `icons.py` hold style and icons. Colours are variables from `palette.py`.
- A next step links to the sim read tool that fits its words (deploy words to deployments, metric words to metrics, else logs).

## Tasks

- [x] Tests first, then code, then screenshots
- [x] Bump `VERSION` to 0.34.0, `CHANGELOG.md`
