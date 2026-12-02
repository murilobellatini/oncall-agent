---
type: PRD
title: PRD v0.5.1 Traceable releases and open-source docs
release: v0.5.1
spec: none (process)
status: shipped
backfilled: true
---
# PRD v0.5.1: Traceable releases and open-source docs

**Problem:** Release notes did not point to the specs, and open-source intent was undocumented.
**Goal:** Every release links PRD, spec, mocks and traceability; document what the repo stands on.

## Scope

- scripts/release_notes.py
- CONTRIBUTING.md and docs/open-source.md
- Open source slide

**Out of scope:** Making the repo public.

## Tasks

- [x] scripts/release_notes.py
- [x] CONTRIBUTING.md and docs/open-source.md
- [x] Open source slide

## Acceptance

Documentation and tooling release, checked by review.

## Evidence

- 23 tests at this tag, all passing.
- [Release notes](https://github.com/murilobellatini/oncall-agent/releases/tag/v0.5.1) · [Changelog](../../CHANGELOG.md)

*Backfilled on 2026-12-03 from the changelog and git history. The decisions were taken in conversation, not on paper. From v0.8.0 the PRD is written before the work.*
