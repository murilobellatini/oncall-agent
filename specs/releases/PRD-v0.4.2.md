---
type: PRD
title: PRD v0.4.2 Fix found by CI
release: v0.4.2
epic: [EPIC-001](../EPIC-001-autonomous-incident-response.md)
status: shipped
backfilled: true
---
# PRD v0.4.2: Fix found by CI

**Problem:** The first nightly run failed on a clean checkout: the runs/ folder did not exist.
**Goal:** Make a fresh clone run.

## Scope

- Create runs/ before saving a report

**Out of scope:** Anything else.

## Acceptance

AC7.2 (clean clone runs) in [EPIC-001](../EPIC-001-autonomous-incident-response.md); the nightly run passed afterwards.

## Evidence

- 23 tests at this tag, all passing.
- [Release notes](https://github.com/murilobellatini/oncall-agent/releases/tag/v0.4.2) · [Changelog](../../CHANGELOG.md)

*Backfilled on 2026-12-03 from the changelog and git history. The decisions were taken in conversation, not on paper. From v0.8.0 the PRD is written before the work.*
