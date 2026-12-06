---
type: PRD
title: PRD v0.79.9 Release check accepts skipped versions
release: v0.79.9
version: 0.79.9
issue: 168
spec: SPEC-v0.79.9.md
status: in-progress
---
# PRD v0.79.9: Release check accepts skipped versions

**Issue:** [#168](https://github.com/murilobellatini/oncall-agent/issues/168) | **Version:** 0.79.9 | **SPEC:** [SPEC-v0.79.9](SPEC-v0.79.9.md)

**Problem:** after [PR #169](https://github.com/murilobellatini/oncall-agent/pull/169) main tags a skipped version at the commit that first passed it, but the release workflow demands that the tag's `VERSION` equals the tag, so v0.79.1, v0.79.2, v0.79.4, v0.79.5 and v0.79.7 get no release and main CI stays red.
**Goal:** the release check accepts a tag whose commit has an equal or higher `VERSION`; all releases exist and main CI is green.

## Scope

- `release.yml` step 4 compares versions instead of demanding equality
- A test runs the check line for equal, higher and lower cases

**Out of scope:** changing how versions are bumped.

## Tasks

- [x] Test first: `tests/unit/test_release_workflows.py`
- [x] `release.yml`, `VERSION` 0.79.9, `CHANGELOG.md`

## Spec

Criteria SK1 in [SPEC-v0.79.9](SPEC-v0.79.9.md).

## Acceptance

The next main run is green and every release exists: [main runs](https://github.com/murilobellatini/oncall-agent/actions?query=branch%3Amain), [releases](https://github.com/murilobellatini/oncall-agent/releases) (owner).

## Evidence

`tests/unit/test_release_workflows.py`.
