---
type: PRD
title: PRD v0.42.0 Root README on the landing page
release: v0.42.0
version: 0.42.0
issue: 87
spec: SPEC-v0.42.0.md
status: draft
backfilled: false
---
# PRD v0.42.0: Root README on the landing page

**Issue:** [#87](https://github.com/murilobellatini/oncall-agent/issues/87) | **Version:** 0.42.0 | **SPEC:** [SPEC-v0.42.0](SPEC-v0.42.0.md)

**Problem:** GitHub prefers `.github/README.md` over the root `README.md`, so the landing page shows the short `.github` index.
**Goal:** the landing page shows the root README: 0 `README*.md` files in `.github/`.

## Scope

- Rename `.github/README.md` to `.github/INDEX.md`, same content
- Fix the links to it, and the layout test that expects a README in every top-level folder

**Out of scope:** the content of either file, other folders (only `.github` has this special meaning).

## Tasks

- [ ] Tests first in `tests/unit/test_repo_layout.py`
- [ ] Rename the index, fix links, `VERSION` 0.42.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-LP1.1 to AC-LP1.3 in [SPEC-v0.42.0](SPEC-v0.42.0.md).

## Acceptance

The [repo landing page](https://github.com/murilobellatini/oncall-agent) shows the root README (owner).

## Evidence

Filled at release: tests and CI run.
