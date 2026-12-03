---
type: PRD
title: PRD v0.32.0 Run it yourself guide
release: v0.32.0
version: 0.32.0
issue: 63
spec: SPEC-v0.32.0.md
status: built
backfilled: false
---
# PRD v0.32.0: Run it yourself guide

**Issue:** [#63](https://github.com/murilobellatini/oncall-agent/issues/63) | **Version:** 0.32.0 | **SPEC:** [SPEC-v0.32.0](SPEC-v0.32.0.md)

**Problem:** the commands to run the agent are spread over `setup.sh`, `docs/guide.md`, the CI workflows, the pre-push hook and the skills. A newcomer or a showcase viewer cannot run a scenario from one place, and each command is written more than once.
**Goal:** a fresh clone runs a scenario with the guide alone, in 3 commands. One script, `scripts/dev.sh`, holds every command; CI, hooks and skills call it, so each command is written once. The 18 criteria in the SPEC are all tested.

## Scope

- `scripts/dev.sh` with five commands: `setup`, `run <scenario>`, `test`, `check`, `report` (the incident report of the last run) and `bundle`
- `scripts/bundle_docs.py`: all docs plus source in one text file (markdown content) `oncall-agent-solution-v<VERSION>.txt`, outside the repo, for NotebookLM
- A short copy-and-paste guide, `docs/run-it-yourself.md`, linked from `README.md`: all must-know commands in one place (the six above plus sync the board, clean branches, merge queue, publish the deck), one fenced block and one plain line each
- The workflows (`ci.yml`, `nightly-run.yml`), the pre-push hook, `setup.sh` and the skills call `dev.sh` instead of their own copy
- The deck's second slide (Architecture) links to the guide
- The old "Run" section of `docs/guide.md` points to the new guide

**Out of scope:** changing `run.py` or anything in `src/`, a Makefile, Windows support, new checks.

## Tasks

- [x] Tests first: `test_dev_script`, `test_dev_reuse`, `test_dev_guide`, one case in `test_slides_digestible`
- [x] `scripts/dev.sh` (reuses `run.py`, `pytest`, `ruff`, `mypy`, `check_docstrings.py`, `check_legacy_names.py`, `trace_report.py`; new: the `report` printer)
- [x] `setup.sh` stays as a one-line shim that calling `dev.sh setup`
- [x] `ci.yml`, `nightly-run.yml` and `scripts/hooks/pre-push` call `dev.sh`
- [x] `scripts/bundle_docs.py` and `dev.sh bundle`
- [x] `docs/run-it-yourself.md`, shorten the Run section of `docs/guide.md`, link from `README.md`
- [x] Deck slide 2 chip to the guide in `docs/site/deck.html` (replaces the `world.py` chip)
- [x] Skill `hooks`, `AGENTS.md` and `CONTRIBUTING.md` name `dev.sh test` and `dev.sh check`
- [x] Bump `VERSION` to 0.32.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-Y1.1 to AC-Y5.5 in [SPEC-v0.32.0](SPEC-v0.32.0.md): the script, the guide, reuse, the deck link, the bundle.

## Risks

- CI has no `.venv`; the script uses `PYTHON` if set, else `.venv/bin/python`, else `python3`.
- The pre-push hook has local extras (Chromium, branch rules, board gate); those stay in the hook and only the shared commands move.
- A job that installs tools itself (Playwright, gitleaks, pip-audit) keeps its own steps; only duplicated commands move.
- The second slide is at its link budget (4); one chip is swapped for the guide.

## Acceptance

All AC-G criteria pass in the [traceability report](../../docs/traceability.md); one person ran a scenario on a fresh clone with the guide alone.

## Evidence

Built in this PR: 18 criteria, tests `test_dev_script`, `test_dev_reuse`, `test_dev_guide`, `test_bundle_docs`, `test_slides_digestible`; CI, nightly and pre-push call `scripts/dev.sh`.
