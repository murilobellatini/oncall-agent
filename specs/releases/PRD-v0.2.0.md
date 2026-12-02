---
type: PRD
title: PRD v0.2.0 Tool contract and paging rule
release: v0.2.0
spec: specs/SPEC.md
status: shipped
backfilled: true
---
# PRD v0.2.0: Tool contract and paging rule

**Problem:** The scope check against the assignment PDF found two gaps: tool return types differed and a page could happen too early.
**Goal:** Match the PDF tool signatures and page only after a safe fix was tried.

## Scope

- Tool return types as in the PDF
- Paging denied before a fix attempt
- SPEC with acceptance criteria
- Assignment PDF kept as reference

**Out of scope:** New scenarios.

## Tasks

- [x] Tool return types as in the PDF
- [x] Paging denied before a fix attempt
- [x] SPEC with acceptance criteria
- [x] Assignment PDF kept as reference

## Acceptance

AC4.1, AC6.1, AC6.2 in [SPEC](../SPEC.md)

## Evidence

- 15 tests at this tag, all passing.
- [Release notes](https://github.com/murilobellatini/oncall-agent/releases/tag/v0.2.0) · [Changelog](../../CHANGELOG.md)

*Backfilled on 2026-12-03 from the changelog and git history. The decisions were taken in conversation, not on paper. From v0.8.0 the PRD is written before the work.*
