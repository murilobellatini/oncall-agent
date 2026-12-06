---
type: PRD
title: PRD v0.82.0 Verbosity levels for run.py
release: v0.82.0
version: 0.82.0
issue: 179
spec: SPEC-v0.82.0.md
status: in-progress
---
# PRD v0.82.0: Verbosity levels for run.py

**Issue:** [#179](https://github.com/murilobellatini/oncall-agent/issues/179) | **Version:** 0.82.0 | **SPEC:** [SPEC-v0.82.0](SPEC-v0.82.0.md)

**Problem:** `run.py` prints the steps but not the trigger or the start of the reasoning loop, and cannot show the model calls live.
**Goal:** one flag, three levels; the default prints the reasoning and decision at each step and the final IncidentReport, as the [assignment](../../docs/reference/Interview_Assignment.pdf) requires.

## Scope

- `--verbosity quiet|normal|full` (default `normal`) in `run.py` only; `--quiet` stays as an alias of `quiet`
- `normal`: trigger, loop start, every step, tool calls and results, final report
- `full`: `normal` plus every model call, request and response, live
- `verbose.json` and the report page as today (saved at `normal` and `full`)

**Out of scope:** any other service, the report contract.

## Tasks

- [x] Test first: `tests/unit/test_verbosity.py`
- [x] Flag, trigger lines, live echo in `core/recorder.py`
- [x] Docs, `VERSION` 0.82.0, `CHANGELOG.md`

## Spec

Criteria VL1.1 to VL3.3 in [SPEC-v0.82.0](SPEC-v0.82.0.md).

## Acceptance

Run `python run.py --scenario clean --offline` and read it against the assignment (owner).

## Evidence

`tests/unit/test_verbosity.py`.
