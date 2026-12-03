---
type: PRD
title: PRD v0.31.0 Automatic release tags
release: v0.31.0
version: 0.31.0
issue: 71
spec: SPEC-v0.31.0.md
status: in progress
backfilled: false
---
# PRD v0.31.0: Automatic release tags

**Issue:** [#71](https://github.com/murilobellatini/oncall-agent/issues/71) | **Version:** 0.31.0 | **SPEC:** [SPEC-v0.31.0](SPEC-v0.31.0.md)

**Problem:** tags and releases stopped at v0.13.0 while `VERSION` is 0.15.0. Ten versions had no tag or release by the build (0.13.1 to 0.15.0, 0.17.0, 0.18.0, 0.23.0, 0.24.0, 0.27.0, 0.30.0), because tagging was a manual step nobody remembered.
**Goal:** every `VERSION` bump merged to main gets its tag and GitHub release with no manual step, the gaps are filled, and one check fails the PR or the build when a version lacks its PRD, SPEC, index row, tag or release.

## Scope

- A workflow on push to main creates the tag on the merge commit and the release from the `CHANGELOG` entry, if missing
- The same run tags any `CHANGELOG` version that has no tag (the backfill), at the commit that set it in `VERSION`
- `scripts/check_releases.py`: a PR that bumps `VERSION` needs a `CHANGELOG` entry and a new version; one consistency check across PRD, SPEC, both indexes, `VERSION`, `CHANGELOG`, tags and releases
- Runs in CI, in the pre-push hook and after each tagging run
- One rule in the constitution (still 900 words or less); the skills `close` and `board` point to it
- Missing index rows added in `specs/releases/README.md`

**Out of scope:** branch protection (issue #9), changing the tests the release workflow runs, tags for versions not in the `CHANGELOG`.

## Tasks

- [x] Tests first: `test_release_tag`, `test_check_releases`, `test_release_workflows`
- [x] `scripts/release_tag.py` and workflow `tag.yml`; `release.yml` takes a tag by hand or from `tag.yml`
- [x] `scripts/check_releases.py`, CI job `releases`, pre-push step
- [x] Constitution rule, skills `close` and `board`, rows in `specs/releases/README.md`
- [x] Bump `VERSION` to 0.31.0, `CHANGELOG.md`, criteria name their tests

## Spec

Criteria AC-RT1.1 to AC-RT6.1 in [SPEC-v0.31.0](SPEC-v0.31.0.md): tag and release, backfill, PR check, consistency check, the rule, the index cap.

## Risks

- A tag made with the default token does not start other workflows, so `tag.yml` starts `release.yml` itself.
- The backfill tags old commits. The list is in the SPEC; the owner approves it before the build.
- The first run on main also runs the checks on old versions; the backfill goes first, so it passes.
- Versions held by other specs are not in the `CHANGELOG`, so none is tagged.

## Acceptance

All AC-RT criteria pass in the [traceability report](../../docs/traceability.md); after the merge, `gh release list` matches the `CHANGELOG`.

## Evidence

140+ tests pass; the first run on main tags the gaps and releases them (checked at close).
