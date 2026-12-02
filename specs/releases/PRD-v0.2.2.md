---
type: PRD
title: PRD v0.2.2 Constitution and AI-tool pointers
release: v0.2.2
spec: none (process)
status: shipped
backfilled: true
---
# PRD v0.2.2: Constitution and AI-tool pointers

**Problem:** Principles lived in the owner's head, and AI tools had no shared instructions.
**Goal:** Write the principles down, enforce them with tests, and let any AI tool follow the workflow.

## Scope

- CONSTITUTION.md with enforcement tests
- AGENTS.md plus pointers for Claude Code, Copilot, Cursor, Gemini
- Spec template and /spec command

**Out of scope:** Skills.

## Tasks

- [x] CONSTITUTION.md with enforcement tests
- [x] AGENTS.md plus pointers for Claude Code, Copilot, Cursor, Gemini
- [x] Spec template and /spec command

## Acceptance

Hygiene tests: methods under 70 lines, files about 300 lines, no key-like strings.

## Evidence

- 18 tests at this tag, all passing.
- [Release notes](https://github.com/murilobellatini/oncall-agent/releases/tag/v0.2.2) · [Changelog](../../CHANGELOG.md)

*Backfilled on 2026-12-03 from the changelog and git history. The decisions were taken in conversation, not on paper. From v0.8.0 the PRD is written before the work.*
