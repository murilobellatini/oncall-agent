---
type: PRD
title: PRD v0.79.8 Tidy README and run guide
release: v0.79.8
version: 0.79.8
issue: 160
spec: SPEC-v0.79.8.md
status: in-progress
---
# PRD v0.79.8: Tidy README and run guide

**Issue:** [#160](https://github.com/murilobellatini/oncall-agent/issues/160) | **Version:** 0.79.8 | **SPEC:** [SPEC-v0.79.8](SPEC-v0.79.8.md)

**Problem:** the README quick start uses old commands, the run guide is one long page and the SDD chart always takes the space.
**Goal:** the docs part of #160 before the interview: the quick start matches the handbook, the run guide opens by group, the SDD chart is collapsed.

## Scope

- README quick start uses `scripts/dev.sh` like the handbook and points to the handbook and the run guide
- `docs/run-it-yourself.md` grouped in collapsed accordions, every command and link kept, handbook linked
- README SDD chart in a collapsed accordion

**Out of scope:** the sweep of branches, worktrees, stale PRs and the status comment on every issue; it needs the owner's dry-run review and stays on a follow-up card.

## Tasks

- [x] Test first: `tests/unit/test_docs_tidy.py`
- [x] README and run guide
- [x] `VERSION` 0.79.8, `CHANGELOG.md`

## Spec

Criteria TD1 in [SPEC-v0.79.8](SPEC-v0.79.8.md).

## Acceptance

Read the page and the README: [README.md](https://github.com/murilobellatini/oncall-agent/blob/main/README.md), [run-it-yourself](https://github.com/murilobellatini/oncall-agent/blob/main/docs/run-it-yourself.md) (owner).

## Evidence

`tests/unit/test_docs_tidy.py`.
