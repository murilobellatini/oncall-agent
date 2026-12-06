---
type: Spec
title: SPEC v0.78.2 Main CI: tags, releases and move comments
release: v0.78.2
version: 0.78.2
issue: 149
prd: PRD-v0.78.2.md
status: in-progress
---
# SPEC v0.78.2: Main CI: tags, releases and move comments

**Issue:** [#149](https://github.com/murilobellatini/oncall-agent/issues/149) | **Version:** 0.78.2 | **PRD:** [PRD-v0.78.2](PRD-v0.78.2.md)

Recommended model: Sonnet (two small scripts, pure functions).

## Test strategy

Offline unit tests with a mocked `fetch`, `sleep` and `gh`: `tests/unit/test_release_race.py`, `tests/unit/test_comment_rule.py`. No network, no cost. The real proof is the next push to `main`.

## Acceptance criteria

### RC1 No race between the tag step and the remote check
- **AC-RC1.1** Given a tag whose release is still being built, when the remote check runs, then it polls until the release exists, and does not sleep when none is pending. *Test: `unit/test_release_race`*
- **AC-RC1.2** Given a release that never appears, when the bounded wait ends, then the check fails and says `still missing after N s`. *Test: `unit/test_release_race`*
- **AC-RC1.3** Given a missing tag, when checked, then it is not waited for and fails at once. *Test: `unit/test_release_race`*

### RC2 One release per tag
- **AC-RC2.1** Given `release.yml`, when read, then a concurrency group per tag keeps the tag push and the dispatch from building the same release at once. *Test: `unit/test_release_workflows`*
- **AC-RC2.2** Given `gh release create` loses the race (HTTP 422) and the release exists, when step 7 runs, then it passes. *Test: `unit/test_release_workflows`*

### CM1 Comment on every move
- **AC-CM1.1** Given a move, when the last comment is missing or older than the move, then the comment counts as missing. *Test: `unit/test_comment_rule`*
- **AC-CM2.1** Given a card in Acceptance or Spec Review, when `gates.py close` runs, then it flags a missing comment after the move. *Test: `unit/test_comment_rule`*
- **AC-CM2.2** Given a closed issue, when `gates.py close` runs, then it flags a last comment older than the close. *Test: `unit/test_comment_rule`*
- **AC-CM3.1** Given a standard comment, when read, then it says what was done, links the PR and tells the owner what to do next. *Test: `unit/test_comment_rule`*
- **AC-CM3.2** Given a move to Acceptance by `sync_board.py`, when no comment came after the move, then it posts the standard comment, otherwise nothing. *Test: `unit/test_comment_rule`*
- **AC-CM4.1** Given the skills `close` and `board`, when read, then both state the rule and point to `CONSTITUTION.md`. *Test: `unit/test_comment_rule`*

## Tasks

- [x] Tests first
- [x] Code and skills
- [x] `VERSION` 0.78.2, `CHANGELOG.md`, ACs name their tests

## Evidence

After the merge: the next main run is green and #149 carries a comment after each move.
