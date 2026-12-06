---
type: Spec
title: SPEC v0.79.3 Main CI: versions, banner, tags and comments
release: v0.79.3
version: 0.79.3
issue: 149
prd: PRD-v0.79.3.md
status: in-progress
---
# SPEC v0.79.3: Main CI: versions, banner, tags and comments

**Issue:** [#149](https://github.com/murilobellatini/oncall-agent/issues/149) | **Version:** 0.79.3 | **PRD:** [PRD-v0.79.3](PRD-v0.79.3.md)

Recommended model: Sonnet (small scripts with pure functions).

## Test strategy

Offline unit tests: pure functions with fake tags, fake PR lists and fake clocks, workflows read as text. No network, no cost. The real proof is the next push to `main`.

## Acceptance criteria

### MC1 No duplicate version
- **AC-MC1.1** Given a PR whose `VERSION` has a tag on main, when the check runs, then it fails and names the version. *Test: `unit/test_version_clash`*
- **AC-MC1.2** Given a PR whose `VERSION` equals the one of another open PR, when the check runs, then it fails and names that PR. *Test: `unit/test_version_clash`*
- **AC-MC1.3** Given a free version, or a PR that does not bump, when the check runs, then it passes. *Test: `unit/test_version_clash`*
- **AC-MC1.4** Given `ci.yml`, when read, then a pull request step runs `version_clash.py`. *Test: `unit/test_version_clash`*

### MC2 README banner
- **AC-MC2.1** Given a hero banner that shows another version than `VERSION`, when the check runs, then it fails and says to run `make_diagrams.py --banners`; the right version passes. *Test: `unit/test_version_clash`*

### MC3 Tags
- **AC-MC3.1** Given the tag step, when read, then it uses `BOARD_TOKEN`. *Test: `unit/test_release_workflows`*

### RC1 No race between the tag step and the remote check
- **AC-RC1.1** Given a tag whose release is still being built, when the remote check runs, then it polls until the release exists, and does not sleep when none is pending. *Test: `unit/test_release_race`*
- **AC-RC1.2** Given a release that never appears, when the bounded wait ends, then the check fails and says `still missing after N s`. *Test: `unit/test_release_race`*
- **AC-RC1.3** Given a missing tag, when checked, then it is not waited for and fails at once. *Test: `unit/test_release_race`*

### RC2 One release per tag
- **AC-RC2.1** Given `release.yml`, then a concurrency group per tag keeps the tag push and the dispatch from building the same release at once. *Test: `unit/test_release_workflows`*
- **AC-RC2.2** Given `gh release create` loses the race (HTTP 422) and the release exists, then the step passes. *Test: `unit/test_release_workflows`*

### CM Comment on every move
- **AC-CM1.1** Given a move, when the last comment is missing or older, then the comment counts as missing. *Test: `unit/test_comment_rule`*
- **AC-CM2.1** Given a card in Acceptance or Spec Review, when `gates.py close` runs, then a missing comment after the move is flagged. *Test: `unit/test_comment_rule`*
- **AC-CM2.2** Given a closed issue whose last comment is older than the close, then `gates.py close` flags it. *Test: `unit/test_comment_rule`*
- **AC-CM3.1** Given the standard comment, then it says what was done, links the PR and tells the owner what to do. *Test: `unit/test_comment_rule`*
- **AC-CM3.2** Given a move to Acceptance by `sync_board.py` with no later comment, then the standard comment is posted, otherwise nothing. *Test: `unit/test_comment_rule`*
- **AC-CM4.1** Given the skills `close` and `board`, then both state the rule and point to `CONSTITUTION.md`. *Test: `unit/test_comment_rule`*

## Tasks

- [x] Tests first
- [x] Script, workflow step, code from [PR #159](https://github.com/murilobellatini/oncall-agent/pull/159)
- [x] `VERSION` 0.79.3, `CHANGELOG.md`, ACs name their tests

## Evidence

After the merge: a green main run and releases up to v0.79.3.
