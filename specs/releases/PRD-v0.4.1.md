---
type: PRD
title: PRD v0.4.1 CI and nightly real run
release: v0.4.1
spec: none (infra)
status: shipped
backfilled: true
---
# PRD v0.4.1: CI and nightly real run

**Problem:** The agent was only tested locally.
**Goal:** Run tests on every push and the four scenarios against real Gemini every night.

## Scope

- ci and nightly-run workflows
- scripts/check_run.py outcome check
- GitHub releases for every version

**Out of scope:** Dependency and security scans.

## Tasks

- [x] ci and nightly-run workflows
- [x] scripts/check_run.py outcome check
- [x] GitHub releases for every version

## Acceptance

CI green on push; nightly matrix of four scenarios checked against expected outcomes.

## Evidence

- 23 tests at this tag, all passing.
- [Release notes](https://github.com/murilobellatini/oncall-agent/releases/tag/v0.4.1) · [Changelog](../../CHANGELOG.md)

*Backfilled on 2026-12-03 from the changelog and git history. The decisions were taken in conversation, not on paper. From v0.8.0 the PRD is written before the work.*
