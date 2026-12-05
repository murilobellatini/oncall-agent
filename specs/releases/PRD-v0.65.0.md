---
type: PRD
title: PRD v0.65.0 Dataclasses and literals
release: v0.65.0
version: 0.65.0
issue: 106
spec: SPEC-v0.65.0.md
status: draft
backfilled: false
---
# PRD v0.65.0: Dataclasses and literals

**Issue:** [#106](https://github.com/murilobellatini/oncall-agent/issues/106) | **Version:** 0.65.0 | **SPEC:** [SPEC-v0.65.0](SPEC-v0.65.0.md)

**Problem:** the code passes lists of dicts and bare strings like `"ESCALATED"` or `"P1"` around, so a typo passes every check and a reader must guess each shape.
**Goal:** 0 lists of dicts in the typed layers (core, safety, sim, tools, report), each fixed word defined once, a check that keeps it so, and no change to a saved report.

## Scope

- Dataclasses for the report parts, the sim data, the pages and the journey items; `StrEnum` for the fixed words.
- `scripts/check_typed_shapes.py` in CI and pre-push, one constitution rule and its map row.
- Docstrings in `run.py` and in the files ruff excludes; the `src/` README brought up to date.

**Out of scope:** the saved JSON format, the Gemini wire format, the scenario files ([#108](https://github.com/murilobellatini/oncall-agent/issues/108)), the report page ([#107](https://github.com/murilobellatini/oncall-agent/issues/107)).

## Tasks

- [ ] Tests first (see the SPEC)
- [ ] Words, report parts, sim data, journey items
- [ ] The check, the rule, the docstrings, the README
- [ ] Bump `VERSION`, `CHANGELOG.md`

## Spec

Criteria DL1 to DL10 in [SPEC-v0.65.0](SPEC-v0.65.0.md).

## Acceptance

Every criterion passes in the traceability report; the four sample runs load and save byte for byte.

## Evidence

Filled at release: tests, CI run, release notes.
