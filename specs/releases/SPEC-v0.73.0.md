---
type: Spec
title: Spec v0.73.0 Add a scenario with one command
release: v0.73.0
version: 0.73.0
issue: 133
prd: PRD-v0.73.0.md
status: in-progress
---
# SPEC v0.73.0: Add a scenario with one command

**Issue:** [#133](https://github.com/murilobellatini/oncall-agent/issues/133) | **Version:** 0.73.0 | **PRD:** [PRD-v0.73.0](PRD-v0.73.0.md)

`scripts/dev.sh add` reuses the scenario loader, the benchmark runner, the journey build, the summary and `make_deck.py`; it adds no second copy of them. Effort: about 1 day.

## Design

Offline the model is `offline-script` (the scripted run): free, seconds, shown on the slide, never recommended. `--live` uses the real model, under 2 cents per run. Files are written only when their text changes, so a repeat says "nothing to do". The run page lives at `journey/runs/<model>/<case>/<n>/report.html`; the deck opens `deck.html#quality/<case>/<model>`.

## Test strategy

Unit tests in `tests/unit/test_add_scenario.py` run the command on a temporary copy with fakes (scripted model, fake deck build); nothing live in tests or CI.

## Acceptance criteria

### AD1 One command
- **AC-AD1.1** Given a scenario file, when `add` runs offline, then it checks, simulates, renders, benchmarks, renders run pages, updates the summary and the deck, one line per step, and prints the links to the new row and the run journey. *Test: `unit/test_add_scenario`*
- **AC-AD1.2** Given a wrong file or wrong options, when `add` runs, then every problem is listed at once and nothing is written. *Test: `unit/test_add_scenario`*
- **AC-AD1.3** Given a step that fails, when `add` runs, then the rest is not run and the last line names the step. *Test: `unit/test_add_scenario`*

### AD2 Slide 6 from the files
- **AC-AD2.1** Given a new scenario file, when the deck data is built, then it has a tab, one row per run without pass or fail, and how to make a golden. *Test: `unit/test_add_scenario`*
- **AC-AD2.2** Given a new model on an existing scenario, when `add --live --model M` runs, then only its card and rows are added, with no code edit. *Test: `unit/test_add_scenario`*
- **AC-AD2.3** Given the saved runs, when rendered, then each has its page with the model chip and the Evaluation tab; a second render skips them and a forced one gives the same bytes. *Test: `unit/test_add_scenario`*
- **AC-AD2.4** Given the slide 6 modal, when a model opens, then each run row links its journey page with the external-link arrow; `#quality/<case>/<model>` opens it. *Test: `unit/test_add_scenario`*

### AD3 Idempotent and documented
- **AC-AD3.1** Given `add` ran, when it runs again, then no file changes and it says "nothing to do"; more runs only add the new ones. *Test: `unit/test_add_scenario`*
- **AC-AD3.2** Given the guide, when read, then `scripts/dev.sh add` has a block with the cost per run and the idempotent rule. *Test: `unit/test_add_scenario`*

## Tasks

- [x] Tests first
- [x] Command, deck data and slide
- [x] Bump `VERSION`, `CHANGELOG.md`, name the tests in the AC
