---
type: PRD
title: PRD v0.60.0 Real Gemini samples
release: v0.60.0
version: 0.60.0
issue: 111
spec: SPEC-v0.60.0.md
status: draft proposal
backfilled: false
---
# PRD v0.60.0: Real Gemini samples

**Issue:** [#111](https://github.com/murilobellatini/oncall-agent/issues/111) | **Version:** 0.60.0 | **SPEC:** [SPEC-v0.60.0](SPEC-v0.60.0.md)

**Problem:** the sample runs came from a script, so the deck numbers and the journey pages did not show a real model.
**Goal:** 4 of 4 samples (clean, rollback_fails, injection, flaky_tools) are real Gemini runs, and one command redoes them.

## Scope

- The four samples in `docs/sample-runs/` (json and log) replaced by live runs, one case at a time
- Deck data and journey pages read them; scripts stay for `--offline` tests only
- `scripts/dev.sh samples` regenerates them live, key from `.env`, a few cents
- Live runs by hand only, never in tests, CI or the deck build. A case with a saved result is skipped (free); `--force` reruns it. Saved results are committed and the deck only reads them.

**Out of scope:** changing the scenarios, the report schema or the deck design.

## Tasks

- [ ] Tests first in `tests/unit/test_live_samples.py`
- [ ] Live samples, `scripts/regen_samples.py`, `dev.sh samples`, guide
- [ ] `VERSION` 0.60.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-LS1 to AC-LS9 in [SPEC-v0.60.0](SPEC-v0.60.0.md).

## Acceptance

Open the [rollback_fails report](https://muriloapps.dpdns.org/downloads/oncall-agent/journey/rollback_fails/report.html): its footer names a Gemini model (owner).

## Evidence

Filled at release: tests and CI run.
