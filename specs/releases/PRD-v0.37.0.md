---
type: PRD
title: PRD v0.37.0 Open items need an owner
release: v0.37.0
version: 0.37.0
issue: 65
spec: SPEC-v0.37.0.md
status: draft
backfilled: false
---
# PRD v0.37.0: Open items need an owner

**Issue:** [#65](https://github.com/murilobellatini/oncall-agent/issues/65) | **Version:** 0.37.0 | **SPEC:** [SPEC-v0.37.0](SPEC-v0.37.0.md)

**Problem:** an open item under `Check before closing` that nobody owns keeps a card stuck in In Development, as #61 did.
**Goal:** every open item is ticked or ends with `(owner)` and a link, and a check fails the rest.

## Scope

- Pure rule in `scripts/close_gate.py`, script `scripts/check_open_items.py` (REST only)
- CI workflow `open-items.yml` on pull request and issue events, and the pre-push hook
- Constitution map row, issue and PR templates, skills `issue` and `close`

**Out of scope:** moving cards, GraphQL, editing issue bodies.

## Tasks

- [x] Tests first: `tests/unit/test_check_open_items.py`
- [x] Script, workflow, hook, docs
- [x] Bump `VERSION` to 0.37.0, `CHANGELOG.md`

## Spec

Criteria AC-O1.1 to AC-O3.1 in [SPEC-v0.37.0](SPEC-v0.37.0.md).

## Acceptance

An open item without `(owner)` fails with its name; all items ticked or `(owner)` with a link passes.

## Evidence

Filled at release: tests and CI run.
