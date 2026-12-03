---
type: PRD
title: PRD v0.34.1 Ways diagram tells the truth
release: v0.34.1
version: 0.34.1
issue: 48
spec: SPEC-v0.34.1.md
status: done
backfilled: false
---
# PRD v0.34.1: Ways diagram tells the truth

**Issue:** [#48](https://github.com/murilobellatini/oncall-agent/issues/48) | **Version:** 0.34.1 | **SPEC:** [SPEC-v0.34.1](SPEC-v0.34.1.md)

**Problem:** the ways diagram shows "Card moves itself" and "Issue closes itself", but `sync_board.py` ran only in the local post-merge hook.
**Goal:** run it in the merge queue workflow, on its timer, so the diagram matches reality.

## Scope

- New step in `merge-queue.yml` running `scripts/sync_board.py` (timer and manual runs only)

**Out of scope:** diagram changes.

## Tasks

- [x] Test first in `tests/unit/test_ways_diagram.py`
- [x] Workflow step, `VERSION` 0.34.1, `CHANGELOG.md`

## Spec

Criterion AC-W3.1 in [SPEC-v0.34.1](SPEC-v0.34.1.md).

## Acceptance

The test passes and the workflow runs the sync.
