---
type: PRD
title: PRD v0.78.2 Main CI: tags, releases and move comments
release: v0.78.2
version: 0.78.2
issue: 149
spec: SPEC-v0.78.2.md
status: in-progress
backfilled: false
---
# PRD v0.78.2: Main CI: tags, releases and move comments

**Issue:** [#149](https://github.com/murilobellatini/oncall-agent/issues/149) | **Version:** 0.78.2 | **SPEC:** [SPEC-v0.78.2](SPEC-v0.78.2.md)

**Problem:** [v0.78.1](PRD-v0.78.1.md) made main CI create the tags, but the run still failed: the remote release check ran right after the tag step, before the Release workflows it had started built their releases. Also, cards moved to Acceptance or Spec Review without a comment telling the owner what was done.
**Goal:** main CI is green after a push that creates tags, and every close and every move to Acceptance or Spec Review leaves a comment, enforced by code.

## Scope

- The remote check polls (up to 5 minutes) for the releases of tags that exist, then fails with a clear message
- `release.yml`: one concurrency group per tag, and a release that already exists counts as done (no HTTP 422 failure)
- `sync_board.py` posts a standard comment when it moves a card to Acceptance and no comment came after the move
- `gates.py close` flags a card in Acceptance or Spec Review, or a closed issue, whose last comment is older than the move
- Skills `close` and `board` state the rule and point to the constitution (no new constitution words)

**Out of scope:** the Spec Review comment is written by the agent, not posted by code; old cards are not backfilled.

## Tasks

- [x] Tests first: `tests/unit/test_release_race.py`, `tests/unit/test_comment_rule.py`
- [x] `scripts/ci/releases.py`, `scripts/board/sync_board.py`, skills `close` and `board`
- [x] `VERSION` 0.78.2, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-RC1.1 to AC-CM4.1  in [SPEC-v0.78.2](SPEC-v0.78.2.md).

## Acceptance

Releases v0.76.0 to v0.78.2 exist: [releases](https://github.com/murilobellatini/oncall-agent/releases) (owner).
