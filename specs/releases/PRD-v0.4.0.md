---
type: PRD
title: PRD v0.4.0 Agentic loop and traceability
release: v0.4.0
epic: [EPIC-001](../EPIC-001-autonomous-incident-response.md)
status: shipped
backfilled: true
---
# PRD v0.4.0: Agentic loop and traceability

**Problem:** The loop and the single-agent decision had no criteria, and nothing showed criteria passing.
**Goal:** Define the loop and one-agent design as testable stories and report pass or fail per criterion.

## Scope

- EPIC-001 S8 and S9
- Five new tests
- scripts/trace_report.py and docs/traceability.md
- Tools-by-risk diagram

**Out of scope:** Sub-agents.

## Acceptance

AC8.1 to AC8.3, AC9.1, AC9.2 in [EPIC-001](../EPIC-001-autonomous-incident-response.md)

## Evidence

- 23 tests at this tag, all passing.
- [Release notes](https://github.com/murilobellatini/oncall-agent/releases/tag/v0.4.0) · [Changelog](../../CHANGELOG.md)

*Backfilled on 2026-12-03 from the changelog and git history. The decisions were taken in conversation, not on paper. From v0.8.0 the PRD is written before the work.*
