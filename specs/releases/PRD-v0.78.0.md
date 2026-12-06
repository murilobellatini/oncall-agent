---
type: PRD
title: PRD v0.78.0 Clean merged worktrees
release: v0.78.0
version: 0.78.0
issue: 102
spec: SPEC-v0.78.0.md
status: in-progress
backfilled: false
---
# PRD v0.78.0: Clean merged worktrees

**Issue:** [#102](https://github.com/murilobellatini/oncall-agent/issues/102) | **Version:** 0.78.0 | **SPEC:** [SPEC-v0.78.0](SPEC-v0.78.0.md)

**Problem:** after a pull, branches of merged pull requests fail to delete because an old worktree folder still uses them, so finished branches and folders pile up.
**Goal:** after a pull, 0 merged or closed branches and 0 of their clean worktrees are left, and nothing with work in it is ever removed.

## Scope

- In the post-merge "clean branches" step, for each branch whose pull request is merged or closed: remove its worktree if clean, then delete the branch
- Keep open pull requests, dirty worktrees and branches without a pull request
- Never force: a failure stays a clear warning
- Same coloured, timed output as the other hook steps

**Out of scope:** remote branches, the main worktree, new hooks, GraphQL.

## Tasks

- [x] Tests first in `tests/unit/test_clean_branches.py`
- [x] `scripts/board/clean_branches.sh`: remove the worktree, then delete the branch, no force
- [x] `VERSION` 0.78.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-CW1.1 to AC-CW1.7 in [SPEC-v0.78.0](SPEC-v0.78.0.md).

## Acceptance

After a pull, no merged branch or worktree is left: run `git worktree list` and `git branch` ([how to check](https://github.com/murilobellatini/oncall-agent/blob/main/docs/run-it-yourself.md)) (owner).

## Evidence

`tests/unit/test_clean_branches.py`: 8 tests, no network.
