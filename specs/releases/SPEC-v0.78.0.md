---
type: Spec
title: SPEC v0.78.0 Clean merged worktrees
release: v0.78.0
version: 0.78.0
issue: 102
prd: PRD-v0.78.0.md
status: in-progress
---
# SPEC v0.78.0: Clean merged worktrees

**Issue:** [#102](https://github.com/murilobellatini/oncall-agent/issues/102) | **Version:** 0.78.0 | **PRD:** [PRD-v0.78.0](PRD-v0.78.0.md)

Recommended model: Sonnet (one shell script, stubbed `gh`).

## Test strategy

Shell tests in `tests/unit/test_clean_branches.py` build a throwaway git repo with real branches and worktrees and a stub `gh` on `PATH` that returns the pull request state per branch. No network, no cost. The script lives in `scripts/board/clean_branches.sh`, runs from the post-merge hook, and uses only the safe delete (`-d`) and a worktree remove without `--force`, so a refusal by git is the safety net and is reported as a warning.

## Acceptance criteria

### CW1 Clean finished branches and worktrees
- **AC-CW1.1** Given a branch with a merged pull request and a clean worktree, when cleaned, then the worktree is removed, then the branch is deleted. *Test: `unit/test_clean_branches`*
- **AC-CW1.2** Given a branch with a closed pull request, when cleaned, then it is treated like a merged one. *Test: `unit/test_clean_branches`*
- **AC-CW1.3** Given a branch with an open pull request, when cleaned, then its branch and worktree are kept. *Test: `unit/test_clean_branches`*
- **AC-CW1.4** Given a merged branch whose worktree has uncommitted changes, when cleaned, then both stay and a warning names the branch. *Test: `unit/test_clean_branches`*
- **AC-CW1.5** Given a branch with no pull request, when cleaned, then both stay. *Test: `unit/test_clean_branches`*
- **AC-CW1.6** Given a refusal by git (for example a squash-merged branch git cannot safe-delete), when cleaned, then nothing is forced and the run warns instead; the script has no `branch -D`, no `--force`. *Test: `unit/test_clean_branches`*
- **AC-CW1.7** Given any run, when cleaned, then each branch prints a coloured, timed line with its action and reason. *Test: `unit/test_clean_branches`*

## Tasks

- [x] Tests first
- [x] `scripts/board/clean_branches.sh`
- [x] `VERSION` 0.78.0, `CHANGELOG.md`, ACs name their tests

## Evidence

`tests/unit/test_clean_branches.py`: 8 tests, no network.
