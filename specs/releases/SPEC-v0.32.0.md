---
type: Spec
title: SPEC v0.32.0 Run it yourself guide
release: v0.32.0
version: 0.32.0
issue: 63
prd: PRD-v0.32.0.md
status: built
---
# SPEC v0.32.0: Run it yourself guide

**Issue:** [#63](https://github.com/murilobellatini/oncall-agent/issues/63) | **Version:** 0.32.0 | **PRD:** [PRD-v0.32.0](PRD-v0.32.0.md)

One script, one guide. The guide shows what to type; the script is the only place the commands live. The acceptance criteria use the line format `trace_report.py` reads.

**Implementation model: Sonnet.** Shell, workflow YAML, a small Python script and one deck chip across several files need care and judgement, but no hard design; Haiku risks missing a duplicate, Opus is not needed.

## Test strategy

- Unit tests with fakes. The script takes `DEV_DRY=1`, which prints each command instead of running it, so tests need no network, no venv and no cost.
- `run clean --offline` is the only real run: it uses the scripted fake LLM, so no key.
- Reuse is tested by reading the workflow, hook and skill files as text.
- `bundle_docs.py` takes the repo and output folder as arguments; tests use a tiny fake repo in `tmp_path`.
- Failure paths first: unknown command, unknown scenario, missing key hint.
- A fresh clone run (AC-Y1.1) is checked by hand at close.

## Commands in `scripts/dev.sh`

| Command | Does | Reuses |
|---|---|---|
| `setup [envfile]` | venv, `pip install -r requirements.txt` (dev tools with `--dev`), key into `.env` | body of today's `setup.sh` |
| `run <scenario> [--offline]` | one scenario, prints reasoning, decision and report; saves JSON to `runs/` | `run.py` |
| `test` | all tests, no network | `python -m pytest -q` |
| `check` | ruff, format, docstrings, old names, mypy, criterion-to-test traceability | `ruff`, `scripts/check_docstrings.py`, `scripts/check_legacy_names.py`, `mypy`, `scripts/trace_report.py` |
| `bundle [outdir]` | all docs plus source in one text file (markdown content) `oncall-agent-solution-v<VERSION>.txt`, outside the repo (default a temp folder), for NotebookLM | new: `scripts/bundle_docs.py` |
| `report [scenario]` | print the incident report of the last saved run | new: reads the latest `runs/*.json` (the renderer in `report/`) |

Six commands in the script. Four more must-know commands already exist and are only listed in the guide, not wrapped: `scripts/sync_board.py`, `scripts/clean_branches.sh`, `scripts/merge_queue.py`, `scripts/publish_pi.sh`. The nightly comparison keeps calling `scripts/check_run.py` directly (a CI step, not a person's command).

Not in the script: Playwright, gitleaks, pip-audit, the commit and gate checks. Those need tools or PR context CI installs itself.

## Acceptance criteria

### Y1 The guide
- **AC-Y1.1** Given a fresh clone, when a person follows `docs/run-it-yourself.md`, then `run clean --offline` ends RESOLVED using only the guide. *Test: manual (checked at close)*
- **AC-Y1.2** Given the guide, when read, then it has one fenced block per command (setup, run, test, check, report) with one line of plain explanation each, every command is `scripts/dev.sh <command>`, and each command exists in the script. *Test: `unit/test_dev_guide`*
- **AC-Y1.3** Given the guide, when its links are checked, then none is broken. *Test: `unit/test_dev_guide`*

### Y2 The script
- **AC-Y2.1** Given `dev.sh` with no or an unknown command, when run, then it prints the usage and exits 2. *Test: `unit/test_dev_script`*
- **AC-Y2.2** Given `dev.sh run <scenario>` with a name that is not a scenario, when run, then it fails and lists the valid names. *Test: `unit/test_dev_script`*
- **AC-Y2.3** Given `DEV_DRY=1`, when each command runs, then it prints the commands it would run and runs none. *Test: `unit/test_dev_script`*
- **AC-Y2.4** Given no `GEMINI_API_KEY` and no `--offline`, when `run` starts, then it prints how to get a key or to add `--offline`, and exits 1. *Test: `unit/test_dev_script`*
- **AC-Y2.6** Given a saved run, when `dev.sh report` runs, then it prints that run's incident report; with no run it says to run a scenario first. *Test: `unit/test_dev_script`*
- **AC-Y2.5** Given `dev.sh run clean --offline`, when run, then it ends with status RESOLVED and saves a report in `runs/`. *Test: `unit/test_dev_script`*

### Y3 One place for the commands
- **AC-Y3.1** Given `ci.yml` and `nightly-run.yml`, when read, then the test, lint, type, traceability and scenario steps call `scripts/dev.sh` and none repeats `pytest`, `ruff`, `mypy`, or `run.py` itself. *Test: `unit/test_dev_reuse`*
- **AC-Y3.2** Given `scripts/hooks/pre-push` and `setup.sh`, when read, then they call `dev.sh` for the shared commands. *Test: `unit/test_dev_reuse`*
- **AC-Y3.3** Given the skills and `AGENTS.md`, when read, then they name `scripts/dev.sh test` and `scripts/dev.sh check`, not the raw commands. *Test: `unit/test_dev_reuse`*

### Y5 All must-know commands in one place
- **AC-Y5.1** Given the guide, when read, then it lists setup, run, test, check, report, bundle, sync the board, clean branches, run the merge queue and publish the deck, one fenced block and one plain line each, and every script it names exists. *Test: `unit/test_dev_guide`*
- **AC-Y5.2** Given `README.md`, when read, then it links to `docs/run-it-yourself.md`. *Test: `unit/test_dev_guide`*
- **AC-Y5.3** Given the repo, when `bundle_docs.py` runs, then it writes one file `oncall-agent-solution-v<VERSION>.txt` whose title carries the version and which holds every doc, spec, skill, source file and workflow. *Test: removed (script deleted in v0.76.0, #109)*
- **AC-Y5.4** Given no output folder, when it runs, then it writes to a temp folder outside the repo, adds nothing to the repo, and leaves out `.venv`, `.git`, `.env` and caches. *Test: removed (script deleted in v0.76.0, #109)*
- **AC-Y5.5** Given `dev.sh bundle`, when run, then it calls `bundle_docs.py` and prints the file path. *Test: `unit/test_dev_script`*

### Y4 The deck
- **AC-Y4.1** Given `docs/deck.html`, when read, then slide 2 (Architecture) has a link to the guide and stays inside the slide budget. *Test: `unit/test_slides_digestible`*

## Tasks

Same list as the [PRD](PRD-v0.32.0.md), done in this order.

- [x] Tests first: `test_dev_script`, `test_dev_reuse`, `test_dev_guide`, `test_bundle_docs`, slide case
- [x] `scripts/dev.sh` with setup, run, test, check, report
- [x] CI, nightly, pre-push and `setup.sh` call it
- [x] `scripts/bundle_docs.py` (start from the owner's reference script) and `dev.sh bundle`
- [x] `docs/run-it-yourself.md` with all ten commands, link from `README.md`, and the slide 2 chip
- [x] Skills, `AGENTS.md`, `VERSION` 0.32.0, `CHANGELOG.md`

## Design

### The deck link

Slide 2 already holds 4 chips, the budget limit. The chip for `world.py` (smallest value; the same file is one click from `registry.py`) is replaced by a chip "Run it yourself" to `docs/run-it-yourself.md` on GitHub. No new words on the slide, so the word budget is unchanged. The change is in `scripts/make_deck.py`; `docs/deck.html` is regenerated, not edited.

### Reuse in CI

- `ci.yml` `test` job: step 5 `scripts/dev.sh test`, step 6 `scripts/dev.sh check trace` (writes `docs/traceability.md`). `lint` and `types` jobs keep one step each, but call `dev.sh check` pieces (`dev.sh check lint`, `dev.sh check types`) so each job still shows its own result.
- `nightly-run.yml`: step 5 `scripts/dev.sh run ${{ matrix.scenario }}`, step 6 stays `scripts/check_run.py`.
- `pre-push`: `dev.sh check` and `dev.sh test`; the branch rules, Chromium path and board gate stay in the hook.
- Python and `pip` setup stay in the workflow (`actions/setup-python`); `dev.sh` finds `PYTHON`, then `.venv/bin/python`, then `python3`.

### Mock

Terminal sample, what the guide shows for the first scenario:

```
$ ./scripts/dev.sh setup
venv ready, 12 packages, key found in .env
$ ./scripts/dev.sh run clean --offline
STEP 1  REASONING ... DECISION rollback_deployment
...
STATUS RESOLVED  (6 steps)  report saved: runs/clean-20261203-0314.json
$ ./scripts/dev.sh test
312 passed
```

## Decided (owner asked for the simplest option)

1. `report` is the incident report of the last run; the criterion-to-test check moves into `check`.
2. `setup.sh` stays as a one-line shim: the README, the guide and old links still name it.
3. The guide is a new file, `docs/run-it-yourself.md`: copy and paste, one fenced block per command, one plain line each.
4. Slide 2 swaps the `world.py` chip for the guide; the link budget stays 4.
