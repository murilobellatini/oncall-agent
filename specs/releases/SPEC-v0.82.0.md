---
type: Spec
title: SPEC v0.82.0 Verbosity levels for run.py
release: v0.82.0
version: 0.82.0
issue: 179
prd: PRD-v0.82.0.md
status: in-progress
---
# SPEC v0.82.0: Verbosity levels for run.py

**Issue:** [#179](https://github.com/murilobellatini/oncall-agent/issues/179) | **Version:** 0.82.0 | **PRD:** [PRD-v0.82.0](PRD-v0.82.0.md)

Recommended model: Sonnet.

## Test strategy

Unit tests run `run.py` in process with the scripted model: no network, no cost, no live model. `quiet` is compared with the committed golden.

## Acceptance criteria

### VL1 Normal (default)
- **AC-VL1.1** Given no flag, then the output has the alerts, the deploy and a line announcing the reasoning loop before step 1. *Test: `unit/test_verbosity`*
- **AC-VL1.2** Given no flag, then every step prints reasoning, action, observation and tool call, and the IncidentReport comes last. *Test: `unit/test_verbosity`*
- **AC-VL1.3** Given no flag, then `verbose.json` is saved. *Test: `unit/test_verbosity`*

### VL2 Quiet
- **AC-VL2.1** Given `--verbosity quiet`, then the output equals the golden, with no trigger block and no `verbose.json`. *Test: `unit/test_verbosity`*
- **AC-VL2.2** Given `--quiet`, then it behaves as `--verbosity quiet`. *Test: `unit/test_verbosity`*

### VL3 Full
- **AC-VL3.1** Given `--verbosity full`, then each model call prints its request and its response live, on top of `normal`. *Test: `unit/test_verbosity`*
- **AC-VL3.2** Given `full`, then `report.json` equals the golden and `verbose.json` is saved. *Test: `unit/test_verbosity`*
- **AC-VL3.3** Given `--help` and the code, then the levels are listed and only `run.py` knows the flag. *Test: `unit/test_verbosity`*

## Tasks

- [x] Tests first
- [x] Code
- [x] Bump `VERSION`, `CHANGELOG.md`

## Evidence

`tests/unit/test_verbosity.py`.
