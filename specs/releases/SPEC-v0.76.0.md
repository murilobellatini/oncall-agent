---
type: Spec
title: SPEC v0.76.0 Remove what is not core
release: v0.76.0
version: 0.76.0
issue: 109
prd: PRD-v0.76.0.md
status: done
---
# SPEC v0.76.0: Remove what is not core

**Issue:** [#109](https://github.com/murilobellatini/oncall-agent/issues/109) | **Version:** 0.76.0 | **PRD:** [PRD-v0.76.0](PRD-v0.76.0.md)

Adapted from the draft `SPEC-v0.71.0` on `docs/spec-remove-noncore`, after #107 and #106 landed. This release deletes what nothing calls, also `ci_cost`, `ci_explain` and the CI budget file, and sorts every script into a folder.

## Design

A file stays only if CI, a hook, `dev.sh`, a skill, a test or the deck calls it.

| Path | Action | Why |
|---|---|---|
| `scripts/backfill_steps.py` | delete | one-time backfill, no caller |
| `scripts/bundle_docs.py`, `tests/unit/test_bundle_docs.py`, `dev.sh bundle` | delete | NotebookLM helper, only its own test |
| `scripts/precheck.py` | delete | only a mention in `test_gate_ci`; its tests go |
| `scripts/show_report.py`, `dev.sh report` | delete | the journey `report.html` replaces it |
| `scripts/journey.py` | delete | 10-line wrapper; `dev.sh journey` runs `python -m incident_agent.journey.cli` |
| `scripts/ci_cost.py`, `scripts/ci_explain.py`, `.github/ci-budget.json`, `tests/unit/test_ci_cost.py` | delete | CI cost tooling nothing needs; workflows no longer read the budget |
| `scripts/*.py` | move | into `board/`, `checks/`, `ci/`, `deck/`, `generators/`, `hooks/`, `runs/`; only `dev.sh` and `README.md` stay on top |
| `specs/mocks/`, `specs/planned/`, `tests/fixtures/spec_before_split.md` | delete | the planned intake text is kept in issue #1 |

`test_spec_migration` stays, trimmed: its id-equality test needed the fixture, so only the duplicate-id check remains.

## Acceptance criteria

- **AC-RC1** Given the repo, when listed, then the deleted paths are gone: the dead scripts (also `ci_cost`, `ci_explain`, the budget file), `scripts/journey.py`, `specs/mocks/`, `specs/planned/`, the fixture and `test_bundle_docs`. *Test: `unit/test_repo_clean`*
- **AC-RC2** Given the live Markdown, workflow, hook, skill, script and test files, when read, then none names a deleted path or the verbs `dev.sh report` and `dev.sh bundle`; `scripts/` holds only `dev.sh` and `README.md` on top, and every script has a caller. *Test: `unit/test_repo_clean`*
- **AC-RC3** Given `dev.sh`, when `journey` runs, then it calls `python -m incident_agent.journey.cli`, and the usage lists no `report` or `bundle`. *Test: `unit/test_repo_clean`, `unit/test_dev_script`*
- **AC-RC4** Given the repo, when `dev.sh test` and `dev.sh check` run, then both are green and no existing test lost an assertion except those of the deleted scripts. *Test: manual (close)*

## Tasks

- [x] Tests first: `tests/unit/test_repo_clean.py`
- [x] Delete the files; trim `test_dev_script`, `test_gate_ci`, `test_spec_migration`, `test_repo_layout`; fix docs and indexes
- [x] Bump `VERSION`, `CHANGELOG.md`, ACs name their tests
