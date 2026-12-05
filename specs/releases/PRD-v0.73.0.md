---
type: PRD
title: PRD v0.73.0 Add a scenario with one command
release: v0.73.0
version: 0.73.0
issue: 133
spec: SPEC-v0.73.0.md
status: in-progress
backfilled: false
---
# PRD v0.73.0: Add a scenario with one command

**Issue:** [#133](https://github.com/murilobellatini/oncall-agent/issues/133) | **Version:** 0.73.0 | **SPEC:** [SPEC-v0.73.0](SPEC-v0.73.0.md)

**Problem:** a new scenario or model needs five commands and a code edit before it shows on slide 6.
**Goal:** one command, offline and free by default, takes a scenario file to the slide and prints the links to show live in the interview.

## Scope

- `scripts/dev.sh add <file-or-name> [--model M] [--runs N] [--live] [--judge] [--publish] [--force] [--dry-run]`: check, simulate, journey page, benchmark, run pages, summary, deck data, publish. One line per step and a summary.
- Every benchmark run gets its own journey page; each row of the slide 6 modal links to it.
- Slide 6 is file driven: tabs from `scenarios/*.json`, rows and models from `docs/benchmark/runs/`. No golden: no pass or fail, and how to make one.

**Out of scope:** approving a golden, a real model in tests or CI.

## Tasks

- [x] Tests first, with fakes only
- [x] `scripts/add_scenario.py`, `make_deck.py` slide 6 data, `deck.js` modal links and deep link
- [x] Guide block, `VERSION`, `CHANGELOG.md`

## Spec

Criteria AD1 to AD3 in [SPEC-v0.73.0](SPEC-v0.73.0.md).

## Acceptance

All criteria pass; the owner adds a scenario and sees it on slide 6.

## Evidence

Filled at release.
