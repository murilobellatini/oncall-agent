---
type: PRD
title: PRD v0.34.0 Visual-first incident report
release: v0.34.0
version: 0.34.0
issue: 76
spec: SPEC-v0.34.0.md
status: done
backfilled: false
---
# PRD v0.34.0: Visual-first incident report

**Issue:** [#76](https://github.com/murilobellatini/oncall-agent/issues/76) | **Version:** 0.34.0 | **SPEC:** [SPEC-v0.34.0](SPEC-v0.34.0.md)

**Problem:** the v0.30.0 page is dark and text-heavy. A reader still has to read to learn what broke and what to do.
**Goal:** the owner-approved visual-first page: light, SVG icons, almost no text. A hero, four tiles, your next steps with links and peak-versus-limit bars, the rest folded. Every word comes from the run, every number from the sim.

## Scope

- Hero: status badge, headline, one line, link buttons
- Tiles Cause, Impact, Agent did, Now; Your next steps (P1/P2, one link each); Peak vs limit bars
- Closed sections: Summary, Evidence, Ruled out, Actions and risk, All steps
- `palette.py` gains light neutrals, a text colour and a tint per meaning

**Out of scope:** the Markdown view, the report fields, the deck, real dashboards or pipelines (links are `sim://` read tools).

## Tasks

- [x] Tests first: `tests/unit/test_visual_report.py`
- [x] `glance.py`, `css.py`, `icons.py`, `web.py`, `palette.py`
- [x] Render `rollback_fails` and `clean`, look at the screenshots
- [x] Bump `VERSION` to 0.34.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-RV1.1 to AC-RV1.8 in [SPEC-v0.34.0](SPEC-v0.34.0.md).

## Acceptance

All AC-R criteria pass; the owner compares the rendered page with the approved mock.

## Evidence

Tests green in CI; screenshots of two runs in the PR.
