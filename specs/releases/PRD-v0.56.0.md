---
type: PRD
title: PRD v0.56.0 Create your own case
release: v0.56.0
version: 0.56.0
issue: 76
spec: SPEC-v0.56.0.md
status: draft
backfilled: false
---
# PRD v0.56.0: Create your own case

**Issue:** [#76](https://github.com/murilobellatini/oncall-agent/issues/76) | **Version:** 0.56.0 | **SPEC:** [SPEC-v0.56.0](SPEC-v0.56.0.md)

**Problem:** the owner asked how to add and run a case of their own; the steps were spread over three places, and `run <case> --offline` crashed for a new scenario.
**Goal:** one short guide section where every command was tried and works.

## Scope

- Section "Create your own case" in `docs/run-it-yourself.md`, one example, plain words
- `run.py` falls back to the closest script for a new scenario

**Out of scope:** new commands, new scenario fields.

## Tasks

- [x] Tests first in `tests/unit/test_dev_guide.py`
- [x] Guide section and the `run.py` fix
- [x] `VERSION` 0.56.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-CC1 and AC-CC2 in [SPEC-v0.56.0](SPEC-v0.56.0.md).

## Acceptance

You read the [Create your own case](https://github.com/murilobellatini/oncall-agent/blob/main/docs/run-it-yourself.md#create-your-own-case) section and try the steps (owner).

## Evidence

Filled at release: tests and CI run.
