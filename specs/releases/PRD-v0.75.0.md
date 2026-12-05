---
type: PRD
title: PRD v0.75.0 Dataclasses and literals
release: v0.75.0
version: 0.75.0
issue: 106
spec: SPEC-v0.75.0.md
status: done
backfilled: false
---
# PRD v0.75.0: Dataclasses and literals

**Issue:** [#106](https://github.com/murilobellatini/oncall-agent/issues/106) | **Version:** 0.75.0 | **SPEC:** [SPEC-v0.75.0](SPEC-v0.75.0.md)

**Problem:** the code spells fixed words like `"ESCALATED"` or `"P1"` as bare strings, so a typo passes every check.
**Goal:** each fixed word defined once as a `StrEnum`, the known report parts as dataclasses, a check that keeps it so, and no change to a saved report.

## Scope

- `words.py` with the fixed words; dataclasses for the report parts (`Event`, `Action`, `FollowUp`, `AlertMetric`, `Step`).
- `scripts/check_typed_shapes.py` in `dev.sh check`, CI and pre-push; one constitution rule and its map row.
- Docstrings in `run.py`; the `src/` README brought up to date.

**Out of scope (later cards):** the `journey/` layer, `IncidentReport` holding dataclass parts (its saved JSON form stays plain dicts), `ToolName`, `Service` and `Metric` enums, the saved JSON and the Gemini wire format.

## Tasks

- [x] Tests first (see the SPEC)
- [x] Words, report parts, sim data
- [x] The check, the rule, the docstrings, the README
- [x] Bump `VERSION`, `CHANGELOG.md`

## Acceptance

Every criterion passes in the traceability report; the four sample runs load and save byte for byte.
