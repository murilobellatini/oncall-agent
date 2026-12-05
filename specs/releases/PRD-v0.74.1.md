---
type: PRD
title: PRD v0.74.1 Presentation handbook
release: v0.74.1
version: 0.74.1
issue: 139
spec: SPEC-v0.74.1.md
status: in-progress
backfilled: false
---
# PRD v0.74.1: Presentation handbook

**Issue:** [#139](https://github.com/murilobellatini/oncall-agent/issues/139) | **Version:** 0.74.1 | **SPEC:** [SPEC-v0.74.1](SPEC-v0.74.1.md)

**Problem:** the run-it-yourself guide holds every command, so the few needed in a live demo are hard to find.
**Goal:** one short page with those commands first and the rest collapsed.

## Scope

- `docs/handbook.md`: benchmark a scenario, then add a scenario with a golden and benchmark it, open at the top; everything else collapsed, with a table of contents.
- Linked from `docs/run-it-yourself.md` and the docs index.

**Out of scope:** any code change.

## Tasks

- [x] Test first
- [x] Handbook, links, `VERSION`, `CHANGELOG.md`

## Spec

Criteria HB1.1 to HB1.3 in [SPEC-v0.74.1](SPEC-v0.74.1.md).

## Acceptance

All criteria pass; the owner opens the handbook and finds both demo flows without scrolling.

## Evidence

Filled at release.
