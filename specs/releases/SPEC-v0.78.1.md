---
type: Spec
title: SPEC v0.78.1 Main CI creates release tags
release: v0.78.1
version: 0.78.1
issue: 149
prd: PRD-v0.78.1.md
status: in-progress
---
# SPEC v0.78.1: Main CI creates release tags

**Issue:** [#149](https://github.com/murilobellatini/oncall-agent/issues/149) | **Version:** 0.78.1 | **PRD:** [PRD-v0.78.1](PRD-v0.78.1.md)

Recommended model: Sonnet (two workflow edits, one small script change).

## Test strategy

Offline unit tests: a mocked `sh` for the tag order, workflow-text tests for the tokens and checkout, a fake `gh` for the failure card. No network, no cost. The real proof is the first push to `main` after the merge (see Evidence).

## Acceptance criteria

### TK1 Tags with a token that may touch workflow commits
- **AC-TK1.1** Given `ci.yml`, when the tag step is read, then its `GH_TOKEN` is `secrets.BOARD_TOKEN` with `secrets.GITHUB_TOKEN` as fallback. *Test: `unit/test_release_workflows`*
- **AC-TK1.2** Given tags v0.76.0, v0.77.0 and v0.78.0 are missing, when planned, then they are created oldest first, each at the commit that set its VERSION, only the last as latest. *Test: `unit/test_release_tag`*

### TK2 Releases of old tags
- **AC-TK2.1** Given `release.yml`, when read, then it checks out `main` for its scripts and reads the tag's VERSION and PRD with `git show`, not from the checkout. *Test: `unit/test_release_workflows`*
- **AC-TK2.2** Given a release that exists, when `release.yml` publishes, then it skips instead of failing. *Test: `unit/test_release_workflows`*

### TK3 One cause, one card
- **AC-TK3.1** Given a failed run whose failing step already has an open card, when the card step runs, then it adds a comment with the run link and creates no issue. *Test: `unit/test_main_failure`*
- **AC-TK3.2** Given a failed step with no open card, when the card step runs, then one card is named `Main CI failed: <step>`; when the step is unknown it keeps the run-id name. *Test: `unit/test_main_failure`*

## Tasks

- [x] Tests first
- [x] `ci.yml`, `release.yml`, `scripts/ci/main_failure.py`
- [x] `VERSION` 0.78.1, `CHANGELOG.md`, ACs name their tests

## Evidence

After the merge: the next main run is green and `gh release list` shows v0.76.0 to v0.78.0. If the step still gets a 403, `BOARD_TOKEN` lacks the `workflow` scope (classic) or Workflows write (fine-grained): the owner adds it.
