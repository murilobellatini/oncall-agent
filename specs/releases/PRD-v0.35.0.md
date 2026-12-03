---
type: PRD
title: PRD v0.35.0 Tidy repo structure
release: v0.35.0
version: 0.35.0
issue: 2
spec: SPEC-v0.35.0.md
status: draft
backfilled: false
---
# PRD v0.35.0: Tidy repo structure

**Issue:** [#2](https://github.com/murilobellatini/oncall-agent/issues/2) | **Version:** 0.35.0 | **SPEC:** [SPEC-v0.35.0](SPEC-v0.35.0.md)

**Problem:** an architect opening the repo meets 11 root folders and files, 44 files loose in `docs/` (pages, slides, scripts for the deck, images) and no map. The idea is hard to see.
**Goal:** the repo explains itself in 30 seconds: 6 top-level folders with one job each, a map with one picture in the README, no behaviour change, 0 broken links.

## Scope

- Target tree: `src`, `tests`, `specs`, `docs`, `scripts`, `.github`; `docs/` split into `site/` (slides, deck, playground), `assets/` (generated images) and the written pages
- README as the single entry by audience (reviewer, developer, AI tool) with the map and one architecture picture
- One README index per folder, named by its one job
- Checks that keep it tidy: allowed top-level list, no broken links
- Breaking contract: file paths change (proposed below, owner decides)

**Out of scope:** behaviour, the layers in `src/incident_agent/` (kept: core, llm, tools, safety, report, sim), renaming the package, new content.

## Tasks

- [ ] Tests first: `tests/unit/test_repo_layout.py`
- [ ] Move files with `git mv`, fix every path in scripts, CI, hooks, tests and links
- [ ] README map and folder indexes
- [ ] Architecture picture from `scripts/make_diagrams.py`
- [ ] Bump `VERSION` to 0.35.0, `CHANGELOG.md`

## Spec

Criteria AC-TD1.1 to AC-TD4.2 in [SPEC-v0.35.0](SPEC-v0.35.0.md).

## Acceptance

All criteria pass, `scripts/check_links.py` reports 0 broken, the full suite is green, and the owner confirms the deck still publishes with `scripts/publish_pi.sh`.

## Evidence

Filled at release: tests, CI run, links to release notes and traceability.
