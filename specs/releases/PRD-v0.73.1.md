---
type: PRD
title: PRD v0.73.1 Deck run link and tile fit
release: v0.73.1
version: 0.73.1
issue: 135
spec: SPEC-v0.73.1.md
status: in-progress
backfilled: false
---
# PRD v0.73.1: Deck run link and tile fit

**Issue:** [#135](https://github.com/murilobellatini/oncall-agent/issues/135) | **Version:** 0.73.1 | **SPEC:** [SPEC-v0.73.1](SPEC-v0.73.1.md)

**Problem:** slide 6 does not say how to run or add a case, and the recommended model name overflows its tile.
**Goal:** one link to the guide, and a tile that fits.

## Scope

- Slide 6 "Next" card links to the "Create your own case" section of the run-it-yourself guide.
- The recommended model name wraps and shrinks inside its tile.

**Out of scope:** any other slide change.

## Tasks

- [x] Test first
- [x] Link, CSS, `VERSION`, `CHANGELOG.md`, deck data

## Spec

Criteria RL1.1 to RL1.3 in [SPEC-v0.73.1](SPEC-v0.73.1.md).

## Acceptance

Both criteria pass; the owner opens slide 6 and sees the link and the fitted tile.

## Evidence

Filled at release.
