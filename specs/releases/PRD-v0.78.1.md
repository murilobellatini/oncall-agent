---
type: PRD
title: PRD v0.78.1 Main CI creates release tags
release: v0.78.1
version: 0.78.1
issue: 149
spec: SPEC-v0.78.1.md
status: in-progress
backfilled: false
---
# PRD v0.78.1: Main CI creates release tags

**Issue:** [#149](https://github.com/murilobellatini/oncall-agent/issues/149) | **Version:** 0.78.1 | **SPEC:** [SPEC-v0.78.1](SPEC-v0.78.1.md)

**Problem:** every push to `main` fails at "Tag and release what is missing": the default `GITHUB_TOKEN` gets HTTP 403 creating a tag on a commit that changed `.github/workflows` (v0.76.0). Tags stop at v0.75.1, releases at v0.69.0, and each failed run opened its own backlog card.
**Goal:** after the next push to `main`, tags and releases v0.76.0 to v0.78.0 exist, main CI is green, and one root cause opens one card.

## Scope

- Tag step runs with `BOARD_TOKEN` (repo scope), falling back to `GITHUB_TOKEN`; missing tags are made oldest first
- `release.yml` takes its scripts from `main` and only reads files of the tag with `git show`, so old tags get their release; it skips a release that exists
- Main-failure card is named by the failing step; a later failure with the same step on an open card adds a comment

**Out of scope:** changing the token scopes (owner), re-running old Release runs, moving scripts back.

## Tasks

- [x] Tests first: `tests/unit/test_release_tag.py`, `tests/unit/test_release_workflows.py`, `tests/unit/test_main_failure.py`
- [x] `ci.yml`, `release.yml`, `scripts/ci/main_failure.py`
- [x] `VERSION` 0.78.1, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-TK1.1 to AC-TK3.2 in [SPEC-v0.78.1](SPEC-v0.78.1.md).

## Acceptance

Releases v0.76.0 to v0.78.0 exist: [releases](https://github.com/murilobellatini/oncall-agent/releases) (owner).
