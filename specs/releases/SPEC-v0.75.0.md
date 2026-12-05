---
type: Spec
title: SPEC v0.75.0 Dataclasses and literals
release: v0.75.0
version: 0.75.0
issue: 106
prd: PRD-v0.75.0.md
status: done
---
# SPEC v0.75.0: Dataclasses and literals

**Issue:** [#106](https://github.com/murilobellatini/oncall-agent/issues/106) | **Version:** 0.75.0 | **PRD:** [PRD-v0.75.0](PRD-v0.75.0.md)

## Design

Fixed words become `StrEnum` classes in `src/incident_agent/words.py`, the only place they are spelled. A `StrEnum` equals its string and dumps as it, so the saved JSON does not change. Known report parts are dataclasses (`report/parts.py`, `report/steps.py`) with a `to_dict` that gives the saved form.

**Words:** `Status`, `Severity`, `PageSeverity`, `Priority`, `Team`, `StepType`, `StepCategory`, `RootCategory`, `Level`.

**Converted:** `core`, `safety`, `sim`, `tools` and `report` use the enums and the dataclass parts in place of bare strings and dicts.

**Stays as dicts, on purpose** (the checker allowlist, each with its reason): the saved report form in `report/schema.py`, the Gemini wire format (`llm/gemini.py`, `llm/scripted.py`), the function declarations (`tools/registry.py`) and the model conversation history in `core/agent.py`.

**Contract:** the four sample runs load with `from_dict` and save with `to_dict` byte for byte. A new field is a new schema version, proposed first.

**Check:** `scripts/check_typed_shapes.py`, standard library `ast`, no network. It fails with `file:line: rule` on a `list[dict[...]]` annotation or a fixed word as a bare string in `core`, `safety`, `sim`, `tools`, `report`, `llm` and `run.py`, unless the file is in its allowlist (at most 8 entries, a stale entry fails). It runs in `dev.sh check`, so CI and the pre-push hook run it.

**Later cards:** `journey/` items as dataclasses, `IncidentReport` holding typed parts, `ToolName`, `Service` and `Metric` enums.

## Acceptance criteria

- **AC-DL1** Given each fixed word, when read from `words.py`, then it is a `StrEnum` equal to today's string, and `json.dumps` of a member gives that string. *Test: `unit/test_words`*
- **AC-DL2** Given the four sample runs, when loaded with `from_dict` and saved with `to_dict`, then the JSON equals the committed file with keys in the same order. *Test: `unit/test_report_contract`*
- **AC-DL3** Given the report parts `Event`, `Action`, `FollowUp` and `AlertMetric`, when written with `to_dict`, then they give the dicts the report saved before. *Test: `unit/test_words`*
- **AC-DL4** Given an old report without steps or metrics it loads with them empty, and a step word that is not an enum raises `ValueError` naming it. *Test: `unit/test_report_contract`, `unit/test_words`*
- **AC-DL5** Given the four scenarios run with the scripted model, when the tests of the world, tools, guardrails and scenarios run, then they pass unchanged. *Test: `scenarios`*
- **AC-DL6** Given source with a `list[dict[...]]` annotation or a fixed word as a bare string, when checked, then the checker fails with `file:line: rule`; an allowlisted file passes and a stale entry fails. *Test: `unit/test_check_typed_shapes`*
- **AC-DL7** Given the repo, when the checker runs, then it passes, and `dev.sh check` runs it, so CI and pre-push do. *Test: `unit/test_check_typed_shapes`, `unit/test_dev_script`*
- **AC-DL8** Given `run.py`, when `check_docstrings.py` runs with no arguments, then it reads `run.py` and finds no missing docstring. *Test: `unit/test_check_typed_shapes`*
- **AC-DL9** Given `CONSTITUTION.md` and `src/README.md`, when read, then the rule appears once with a map row, the file is 900 words or less, and the README names every folder under `src/incident_agent/`. *Test: `unit/test_check_typed_shapes`*

## Tasks

- [x] Tests first
- [x] Code
- [x] Bump `VERSION`, `CHANGELOG.md`, ACs name their tests
