---
type: PRD
title: PRD v0.7.0 Playground and a clearer agenda
release: v0.7.0
spec: none (docs)
status: shipped
backfilled: true
---
# PRD v0.7.0: Playground and a clearer agenda

**Problem:** The slides explained the agent but did not let reviewers watch it work.
**Goal:** Replay real recorded runs in the browser, and make the agenda easy to scan.

## Scope

- Playground with four scenarios, gauges, controls
- Try-the-guard widget
- Colour-coded agenda, animated hero
- scripts/make_playground.py

**Out of scope:** Live model calls in the browser.

## Tasks

- [x] Playground with four scenarios, gauges, controls
- [x] Try-the-guard widget
- [x] Colour-coded agenda, animated hero
- [x] scripts/make_playground.py

## Acceptance

Checked by rendering the page; data comes from real recorded runs.

## Evidence

- 23 tests at this tag, all passing.
- [Release notes](https://github.com/murilobellatini/oncall-agent/releases/tag/v0.7.0) · [Changelog](../../CHANGELOG.md)

*Backfilled on 2026-12-03 from the changelog and git history. The decisions were taken in conversation, not on paper. From v0.8.0 the PRD is written before the work.*
