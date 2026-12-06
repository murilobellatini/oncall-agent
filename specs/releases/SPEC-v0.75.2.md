---
type: Spec
title: Spec v0.75.2 Worktree venv
release: v0.75.2
version: 0.75.2
issue: 144
prd: PRD-v0.75.2.md
status: in-progress
---
# SPEC v0.75.2: Worktree venv

**Issue:** [#144](https://github.com/murilobellatini/oncall-agent/issues/144) | **Version:** 0.75.2 | **PRD:** [PRD-v0.75.2](PRD-v0.75.2.md)

One resolver in `scripts/dev.sh`, one command, and the hook uses it. Effort: minutes.

## Test strategy

Unit tests in `tests/unit/test_worktree_venv.py` build a throwaway repo and a worktree with a fake venv python.

## Acceptance criteria

### WV1 Worktree venv
- **AC-WV1.1** Given a worktree with no `.venv`, when `dev.sh python` runs, then it runs the main checkout's python. *Test: `unit/test_worktree_venv`*
- **AC-WV1.2** Given a worktree with its own `.venv`, when `dev.sh python` runs, then it uses that one. *Test: `unit/test_worktree_venv`*
- **AC-WV1.3** Given `pre-push` and `pre-commit`, when read, then it names no `.venv` path and calls `scripts/dev.sh python` (WV1.3 covers the ruff calls too). *Test: `unit/test_worktree_venv`*

### WV2 Fewer full runs
- **AC-WV2.1** Given a push that changes only `*.md`, `specs/` and `docs/`, when `pre-push` runs, then the full tests are skipped and the hygiene tests and links check run instead. *Test: `unit/test_hooks_verbose`*
- **AC-WV2.2** Given a push that changes any other file, when `pre-push` runs, then all tests run. *Test: `unit/test_hooks_verbose`*
- **AC-WV2.3** Given `dev.sh test` just ran, when `check trace` runs and no test or source file is newer, then it reuses that result instead of running pytest again. *Test: `unit/test_worktree_venv`*

## Tasks

- [x] Test first
- [x] Resolver, command, hook, skill line
