---
type: PRD
title: PRD v0.79.7 Tag versions a squash merge skipped
release: v0.79.7
version: 0.79.7
issue: 168
spec: SPEC-v0.79.7.md
status: in-progress
---
# PRD v0.79.7: Tag versions a squash merge skipped

**Issue:** [#168](https://github.com/murilobellatini/oncall-agent/issues/168) | **Version:** 0.79.7 | **SPEC:** [SPEC-v0.79.7](SPEC-v0.79.7.md)

**Problem:** main CI failed at "Tag and release what is missing": `no commit sets VERSION to 0.79.1`. A squash merge went from 0.79.0 to 0.79.3 in one commit, so 0.79.1 and 0.79.2 never had a commit of their own.
**Goal:** a version no commit set is tagged at the first commit that reached a higher version, and main CI is green.

## Scope

- `first_commit` in `scripts/ci/releases.py` falls back to the first commit with a higher VERSION
- A test with a jump in the history

**Out of scope:** changing how bundles bump versions.

## Tasks

- [x] Test first: `tests/unit/test_release_tag.py`
- [x] `first_commit` fallback
- [x] `VERSION` 0.79.7, `CHANGELOG.md`

## Spec

Criteria TG1 in [SPEC-v0.79.7](SPEC-v0.79.7.md).

## Acceptance

The next main run is green and releases v0.79.1 to v0.79.7 exist: [main runs](https://github.com/murilobellatini/oncall-agent/actions?query=branch%3Amain), [releases](https://github.com/murilobellatini/oncall-agent/releases) (owner).

## Evidence

`tests/unit/test_release_tag.py`.
