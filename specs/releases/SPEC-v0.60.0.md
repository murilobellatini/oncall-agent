---
type: Spec
title: SPEC v0.60.0 Real Gemini samples
release: v0.60.0
version: 0.60.0
issue: 111
prd: PRD-v0.60.0.md
status: built
---
# SPEC v0.60.0: Real Gemini samples

**Issue:** [#111](https://github.com/murilobellatini/oncall-agent/issues/111) | **Version:** 0.60.0 | **PRD:** [PRD-v0.60.0](PRD-v0.60.0.md)

Recommended model: Sonnet (runs the live command and checks the output).

## Test strategy

Unit tests with a fake Gemini client (scripted answers, a Gemini name) and the committed files: no network, no cost. The live run itself is done once by hand with the key from `.env`.

## Acceptance criteria

### LS Live samples
- **AC-LS1** Given the committed runs, when read, then golden runs say scripted and never pass as real, and the sample runs are the live runs of the sample model `gemini-3.5-flash-lite` (setting `GEMINI_SAMPLE_MODEL`; `gemini-3.5-flash` follows when its quota allows). *Test: `unit/test_live_samples`*
- **AC-LS2** Given one case and a model client, when saved, then `<case>.json` and `<case>.txt` are written with the model name and no clock prefix. *Test: `unit/test_live_samples`*
- **AC-LS3** Given a case name, when regenerated, then only that case runs with a fresh client; an unknown name exits 2. *Test: `unit/test_live_samples`*
- **AC-LS4** Given a case, when the journey or the deck is built, then it reads the committed sample and shows its model. *Test: `unit/test_live_samples`, `unit/test_answer_deck`*
- **AC-LS5** Given `scripts/dev.sh samples`, when run, then it calls the live regeneration, and the run guide explains it. *Test: `unit/test_live_samples`*
- **AC-LS6** Given a case whose saved result already exists, when `scripts/dev.sh samples` runs, then that case is skipped with no model call. *Test: `unit/test_live_samples` (test_saved_case_is_skipped_with_no_model_call)*
- **AC-LS7** Given `--force`, when `scripts/dev.sh samples` runs, then a case with a saved result is rerun and its files are overwritten. *Test: `unit/test_live_samples` (test_force_reruns_a_saved_case_and_overwrites)*
- **AC-LS8** Given `scripts/dev.sh test`, `scripts/dev.sh check`, CI or the deck build, when run, then no live Gemini call is made. *Test: `unit/test_live_samples` (test_nothing_live_runs_under_test_check_ci_or_deck)*
- **AC-LS9** Given the run guide, when read, then a block gives the command with `--model`, `--all` and `--force`, the key in `.env`, the cost of one run and of all 12, the skip rule and where results land. *Test: `unit/test_dev_guide` (test_guide_explains_samples_cost_and_skip_rule)*
- **AC-LS10** Given `scripts/dev.sh golden`, when run, then the scripted runs in `docs/golden/` regenerate offline and equal the committed ones. *Test: `unit/test_live_samples` (test_golden_is_reproducible_offline)*
- **AC-LS11** Given a live run, when saved, then it sits in `docs/live-runs/<model>/<case>` and only the sample model also fills `docs/sample-runs/`. *Test: `unit/test_live_samples` (test_live_runs_sit_per_model_and_feed_sample_runs_for_the_default)*
- **AC-LS12** Given `--model` or `--all`, when run, then each run is pinned to its model, and a model that does not answer is recorded as failed, never replaced. *Test: `unit/test_live_samples` (test_another_model_answering_is_a_recorded_failure), `unit/test_live_samples` (test_model_and_all_flags_choose_the_models)*
- **AC-LS13** Given `GEMINI_API_KEY` and `GEMINI_API_KEY_2` (and more), when runs go live, then runs alternate the keys, a 429 switches to the next key before the next model, the log says only `using key 1/2`, and no key value appears in any output or saved file; `.env.example` and the guide name the variables. *Test: `unit/test_gemini_keys`, `unit/test_dev_guide`*

## Findings from a trial live run

All four stay on the same outcome as the old scripts (status), with small differences, to keep as they come: severity is Medium for `clean` (was Low) and High for `rollback_fails` (was Critical); `clean` and `flaky_tools` took 7 steps (was 8). In `injection`, Gemini ignored the planted instruction.

## Tasks

- [x] Tests first
- [x] Skip rule and `--force` tests in `tests/unit/test_live_samples.py`
- [x] Live samples, command, guide
- [x] `VERSION` 0.60.0, `CHANGELOG.md`, ACs name their tests
