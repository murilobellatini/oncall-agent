---
type: PRD
title: PRD v0.75.2 Worktree venv
release: v0.75.2
version: 0.75.2
issue: 144
spec: SPEC-v0.75.2.md
status: in-progress
backfilled: false
---
# PRD v0.75.2: Worktree venv

**Issue:** [#144](https://github.com/murilobellatini/oncall-agent/issues/144) | **Version:** 0.75.2 | **SPEC:** [SPEC-v0.75.2](SPEC-v0.75.2.md)

**Problem:** a new git worktree has no `.venv`, so `scripts/hooks/pre-push` fails with `.venv/bin/python: No such file or directory` and the push is blocked.
**Goal:** every worktree pushes with no manual step.

## Scope

- `scripts/dev.sh` picks its own `.venv`, else the main checkout's, else `python3`, and offers `dev.sh python`.
- `pre-push` calls python only through `dev.sh python`.
- Fewer full runs: docs-only pushes skip the full tests (CI still runs them); `check trace` reuses the result of `dev.sh test`.
- Skill line: commit often, push once.

**Out of scope:** changing CI.

## Tasks

- [x] Test first
- [x] `dev.sh`, `pre-push`, hooks skill, `VERSION`, `CHANGELOG.md`

## Spec

Criteria WV1.1 to WV2.3 in [SPEC-v0.75.2](SPEC-v0.75.2.md).

## Acceptance

A push from a fresh worktree passes the hook.

## Evidence

Filled at release.
