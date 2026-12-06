---
type: PRD
title: PRD v0.79.3 Main CI: versions, banner, tags and comments
release: v0.79.3
version: 0.79.3
issue: 149
spec: SPEC-v0.79.3.md
status: in-progress
---
# PRD v0.79.3: Main CI: versions, banner, tags and comments

**Issue:** [#149](https://github.com/murilobellatini/oncall-agent/issues/149) | **Version:** 0.79.3 | **SPEC:** [SPEC-v0.79.3](SPEC-v0.79.3.md)

**Problem:** main CI can ship a duplicate version, leave the README banner on an old one, tag with a token that gets HTTP 403, race its own releases and skip the comment on a card move.
**Goal:** a PR with a taken version or a stale banner fails before merge; tags and releases come out once each; every move leaves a comment.

## Scope

- A PR whose `VERSION` has a tag on main, or equals the `VERSION` of another open PR, fails the check
- The version in the main banner of the [README](https://github.com/murilobellatini/oncall-agent/blob/main/README.md) must equal `VERSION` (the check fails otherwise; `make_diagrams.py --banners` rewrites it)
- Tags use `BOARD_TOKEN` (done in v0.78.1); the release check waits up to 5 minutes for the releases the same run started
- A release is built once per tag (concurrency group; an existing release, HTTP 422, is not an error)
- Every close and move to Acceptance or Spec Review leaves a comment, enforced by `gates.py close`

The race and comment code comes from [PR #159](https://github.com/murilobellatini/oncall-agent/pull/159), which this release replaces.

**Out of scope:** a bot commit to main (the banner is fixed in the PR, never pushed to main by CI).

## Tasks

- [x] Tests first: `test_version_clash`, plus `test_release_race`, `test_comment_rule`, `test_release_workflows` from #159
- [x] `scripts/ci/version_clash.py` and its `ci.yml` step
- [x] Race, concurrency and comment code from #159
- [x] `VERSION` 0.79.3, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria MC1 to MC3, RC1, RC2 and CM1 to CM4 in [SPEC-v0.79.3](SPEC-v0.79.3.md).

## Acceptance

The next run on `main` is green and releases up to v0.79.3 exist: [main runs](https://github.com/murilobellatini/oncall-agent/actions?query=branch%3Amain), [releases](https://github.com/murilobellatini/oncall-agent/releases) (owner).

## Evidence

Unit tests and the green main run after the merge.
