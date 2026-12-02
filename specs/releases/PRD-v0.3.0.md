---
type: PRD
title: PRD v0.3.0 Spec and deliver skills, isolation
release: v0.3.0
spec: none (process)
status: shipped
backfilled: true
---
# PRD v0.3.0: Spec and deliver skills, isolation

**Problem:** Work was not isolated from cost, and the spec and delivery steps were not written down.
**Goal:** Spec-first and small releases as skills, with tests that cannot reach the network or a real key.

## Scope

- Skills spec and deliver
- Test isolation (no key, no network)
- pre-push hook
- docs/metrics-explained.md (p99 and friends)

**Out of scope:** CI.

## Tasks

- [x] Skills spec and deliver
- [x] Test isolation (no key, no network)
- [x] pre-push hook
- [x] docs/metrics-explained.md (p99 and friends)

## Acceptance

Isolation fixture in tests/conftest.py; pre-push blocks red tests.

## Evidence

- 18 tests at this tag, all passing.
- [Release notes](https://github.com/murilobellatini/oncall-agent/releases/tag/v0.3.0) · [Changelog](../../CHANGELOG.md)

*Backfilled on 2026-12-03 from the changelog and git history. The decisions were taken in conversation, not on paper. From v0.8.0 the PRD is written before the work.*
