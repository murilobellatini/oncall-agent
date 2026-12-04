---
type: PRD
title: PRD v0.47.0 Owner checks carry links
release: v0.47.0
version: 0.47.0
issue: 30
spec: SPEC-v0.47.0.md
status: draft
backfilled: false
---
# PRD v0.47.0: Owner checks carry links

**Issue:** [#30](https://github.com/murilobellatini/oncall-agent/issues/30) | **Version:** 0.47.0 | **SPEC:** [SPEC-v0.47.0](SPEC-v0.47.0.md)

**Problem:** an owner check without a link makes you hunt for what to look at.
**Goal:** 100% of open `(owner)` items on Acceptance cards link to exactly what to check.

## Scope

- Skills `write-short`, `issue` and `close`, and both templates, say every owner item is a clickable link, then `(owner)`
- Open Acceptance cards get their checklists revised to match

**Out of scope:** changing `scripts/check_open_items.py`, which already fails an open item without a link.

## Tasks

- [x] Tests first in `tests/unit/test_owner_links.py`
- [x] Skills and templates updated, Acceptance cards revised
- [x] `VERSION` 0.47.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-OL1.1 to AC-OL1.3 in [SPEC-v0.47.0](SPEC-v0.47.0.md).

## Acceptance

You read the rule in the [write-short skill](https://github.com/murilobellatini/oncall-agent/blob/main/.claude/skills/write-short/SKILL.md) (owner).

## Evidence

Filled at release: tests and CI run.
