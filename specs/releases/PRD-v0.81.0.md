---
type: PRD
title: PRD v0.81.0 Verbose run report
release: v0.81.0
version: 0.81.0
issue: 175
spec: SPEC-v0.81.0.md
status: in-progress
---
# PRD v0.81.0: Verbose run report

**Issue:** [#175](https://github.com/murilobellatini/oncall-agent/issues/175) | **Version:** 0.81.0 | **SPEC:** [SPEC-v0.81.0](SPEC-v0.81.0.md)

**Problem:** a run report shows the result, not what the agent received and did. To see the input, the tool returns or what went to Gemini, you must read code or add prints.
**Goal:** `run.py` saves all of it by default, and the report page shows every `IncidentReport` field, collapsed, with links to the raw files. With `--quiet`, 0 bytes change on 5 golden runs.

## Scope

- `run.py` is verbose by default; `--quiet` gives today's output exactly. Every other caller of the agent stays lean
- A verbose run (the default) also saves `verbose.json`: input, every tool call with its return, every Gemini request
- `report.html` lists every field of the report, each collapsed, and links to `report.json` and `verbose.json`
- Keys and secrets never reach a saved file
- Proof that the benchmark, samples, journey, add, deck data and the nightly are untouched

**Out of scope:** verbose in other scripts or the benchmark, a change to the report contract or `schema_version`, a live model in tests.

## Tasks

- [x] Tests first, from [SPEC-v0.81.0](SPEC-v0.81.0.md)
- [x] Recorder, `--quiet` in `run.py`, collapsed fields on the page
- [x] `VERSION` 0.81.0, `CHANGELOG.md`

## Spec

Criteria VB1 to VB3 and VN1 to VN3 in [SPEC-v0.81.0](SPEC-v0.81.0.md).

## Acceptance

All criteria pass. The nightly by hand and a journey re-render are the confirm steps in the SPEC.

## Evidence

Filled at release.
