---
type: PRD
title: PRD v0.1.0 First working agent
release: v0.1.0
spec: specs/SPEC.md
status: shipped
backfilled: true
---
# PRD v0.1.0: First working agent

**Problem:** No runnable answer to the incident exercise existed.
**Goal:** A real Gemini agent that investigates the 03:14 incident, acts safely, verifies and reports.

## Scope

- Tool-calling loop over raw HTTP
- Nine stub tools and a simulated world
- Guardrails, post-action verification, IncidentReport
- Four scenarios, README and playbook

**Out of scope:** Docs polish, CI, specs.

## Tasks

- [x] Tool-calling loop over raw HTTP
- [x] Nine stub tools and a simulated world
- [x] Guardrails, post-action verification, IncidentReport
- [x] Four scenarios, README and playbook

## Acceptance

Baseline: the assignment steps 1 to 5 (investigate, root cause, act, escalate, report). Formalised later as [SPEC](../SPEC.md) S1 to S5.

## Evidence

- 10 tests at this tag, all passing.
- [Release notes](https://github.com/murilobellatini/oncall-agent/releases/tag/v0.1.0) · [Changelog](../../CHANGELOG.md)

*Backfilled on 2026-12-03 from the changelog and git history. The decisions were taken in conversation, not on paper. From v0.8.0 the PRD is written before the work.*
