---
type: PRD
title: PRD v0.40.0 README links the changelog
release: v0.40.0
version: 0.40.0
issue: 2
spec: SPEC-v0.40.0.md
status: draft
backfilled: false
---
# PRD v0.40.0: README links the changelog

**Issue:** [#2](https://github.com/murilobellatini/oncall-agent/issues/2) | **Version:** 0.40.0 | **SPEC:** [SPEC-v0.40.0](SPEC-v0.40.0.md)

**Problem:** the README release table lists three old releases and is a second place to keep fresh.
**Goal:** one link to `CHANGELOG.md` instead.

## Scope

- `README.md`: replace the table with the link
- Nothing synced the table, so no script or hook changes

**Out of scope:** the changelog format.

## Tasks

- [x] Test first in `tests/unit/test_repo_layout.py`
- [x] README, `VERSION` 0.40.0, `CHANGELOG.md`

## Spec

Criterion AC-RN1.1 in [SPEC-v0.40.0](SPEC-v0.40.0.md).

## Acceptance

The README has the changelog link and no release table.

## Evidence

Filled at release: tests and CI run.
