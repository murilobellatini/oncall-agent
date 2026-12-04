---
type: PRD
title: PRD v0.45.0 Add .env.example
release: v0.45.0
version: 0.45.0
issue: 90
spec: SPEC-v0.45.0.md
status: draft
backfilled: false
---
# PRD v0.45.0: Add .env.example

**Issue:** [#90](https://github.com/murilobellatini/oncall-agent/issues/90) | **Version:** 0.45.0 | **SPEC:** [SPEC-v0.45.0](SPEC-v0.45.0.md)

**Problem:** nothing lists the variables the agent reads, so a newcomer guesses the names and where the key goes.
**Goal:** one committed `.env.example` that matches the code: 0 variables read but missing, 0 real-looking keys.

## Scope

- `.env.example` with `GEMINI_API_KEY` (empty) and `GEMINI_MODEL` (optional), one comment each
- A test that compares the variables the code reads with the file
- The run guide and `scripts/dev.sh` point to it; `.env` stays git-ignored

**Out of scope:** CI-only variables (`GITHUB_*`, `GH_TOKEN`), loading logic in `run.py`, other providers.

## Tasks

- [ ] Tests first in `tests/unit/test_env_example.py`
- [ ] Add `.env.example`, link it from the run guide and `scripts/dev.sh`
- [ ] `VERSION` 0.45.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-E1.1 to AC-E1.4 in [SPEC-v0.45.0](SPEC-v0.45.0.md).

## Acceptance

You copy `.env.example` to `.env`, add your key and run the [run guide](../../docs/run-it-yourself.md) (owner).

## Evidence

Filled at release: tests and CI run.
