---
type: PRD
title: PRD v0.69.0 Run any scenario from the CLI
release: v0.69.0
version: 0.69.0
issue: 108
spec: SPEC-v0.69.0.md
status: draft
backfilled: false
---
# PRD v0.69.0: Run any scenario from the CLI

**Issue:** [#108](https://github.com/murilobellatini/oncall-agent/issues/108) | **Version:** 0.69.0 | **SPEC:** [SPEC-v0.69.0](SPEC-v0.69.0.md)

**Problem:** only the four scenarios written in Python can run. To see how the agent copes with another incident, someone has to edit `sim/scenarios.py`, so a reviewer cannot try their own case.
**Goal:** a new scenario is one JSON file of 6 knobs, run offline or with Gemini in 1 command, with 0 lines of code changed. A wrong file fails in under 1 second and names every bad field.

## Scope

- One small JSON format with six knobs: culprit deploy (service, versions, time), metric peaks, tools that time out, rollback blocked, a hostile log line. Every knob is optional and defaults to today's story.
- A loader with plain-word errors, standard library only (no new dependency).
- The four defaults move to `scenarios/clean.json`, `rollback_fails.json`, `injection.json`, `flaky_tools.json`; `scenarios()` reads them, so names and results stay the same.
- `scripts/dev.sh run --scenario-file my.json [--offline]`, `journey`, `samples` and `benchmark` take `--scenario-file my.json` too (since v0.60.0 to v0.67.0 they read the case list from `scenarios()`).
- A new scenario has no golden run: the Evaluation tab says "No approved golden" with the command to make one, and the benchmark records the runs without a score against golden.
- Offline, a file gets a generic script built from its knobs; live, Gemini runs it (key in `.env`).
- The guide [run-it-yourself.md](https://github.com/murilobellatini/oncall-agent/blob/main/docs/run-it-yourself.md) and `dev.sh scenarios --new` show the JSON way.

**Out of scope:** the browser page to build scenarios ([#113](https://github.com/murilobellatini/oncall-agent/issues/113)); new services, metrics or tools beyond today's topology; more than one incident per file; changing the report JSON or the page path `journey/<case>/report.html`.

**Kept for the presentation:** `dev.sh run <name>`, `dev.sh scenarios`, `dev.sh journey [case] [--live] [--publish]`, `dev.sh samples`, `dev.sh benchmark`, `dev.sh golden`, the committed `docs/golden/`, `docs/sample-runs/`, `docs/live-runs/`, the committed Gemini sample runs and the four case names all work as today.

## Tasks

- [x] Tests first: `tests/unit/test_scenario_files.py`, `test_scenario_world.py`, `test_scenario_cli.py`, `tests/scenarios/test_scenario_file_runs.py`
- [x] `sim/scenario_file.py` (load and validate) and the four files in `scenarios/`
- [x] World, tools and report fields read the culprit, deploy and peaks from the scenario, not from constants
- [x] Generic offline script from the knobs in `llm/scripted.py`
- [x] `run.py`, `dev.sh`, `journey/cli.py`, `scripts/regen_samples.py` and `scripts/benchmark.py` take `--scenario-file`; Evaluation tab handles a case with no golden
- [x] Guide and `scenarios --new` text
- [x] `VERSION` 0.69.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-SF1 to AC-SF10 in [SPEC-v0.69.0](SPEC-v0.69.0.md).

## Acceptance

You write a new file from the example, run it offline and live, and open its journey page: the guide in [run-it-yourself.md](https://github.com/murilobellatini/oncall-agent/blob/main/docs/run-it-yourself.md) (owner).

## Evidence

Filled at release: tests and CI run.
