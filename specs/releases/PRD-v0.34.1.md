---
type: PRD
title: PRD v0.34.1 Fix the Tag workflow
release: v0.34.1
version: 0.34.1
issue: 71
spec: SPEC-v0.34.1.md
status: done
backfilled: false
---
# PRD v0.34.1: Fix the Tag workflow

**Issue:** [#71](https://github.com/murilobellatini/oncall-agent/issues/71) | **Version:** 0.34.1 | **SPEC:** [SPEC-v0.34.1](SPEC-v0.34.1.md)

**Problem:** the Tag workflow failed on every push to main at `git push origin v0.13.1`, so no tag or release was made after v0.13.0.
**Goal:** tags are made through the GitHub API, the missing ones from v0.13.1 on are created, and `check_releases.py --remote` reports 0 problems.

## Scope

- `release_tag.py` creates tags with `gh api git/refs`; failures print their error

**Out of scope:** the release workflow and the check itself.

## Tasks

- [x] Tests first: `tests/unit/test_release_tag.py`
- [x] Change `apply` and `sh` in `scripts/release_tag.py`
- [x] Bump `VERSION` to 0.34.1, `CHANGELOG.md`

## Spec

Criteria AC-RT7.1 and AC-RT7.2 in [SPEC-v0.34.1](SPEC-v0.34.1.md).

## Acceptance

After the merge the workflow run is green and every CHANGELOG version has its tag and release.
