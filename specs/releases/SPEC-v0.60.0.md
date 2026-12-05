---
type: Spec
title: SPEC v0.60.0 Real Gemini samples
release: v0.60.0
version: 0.60.0
issue: 111
prd: PRD-v0.60.0.md
status: draft proposal
---
# SPEC v0.60.0: Real Gemini samples

**Issue:** [#111](https://github.com/murilobellatini/oncall-agent/issues/111) | **Version:** 0.60.0 | **PRD:** [PRD-v0.60.0](PRD-v0.60.0.md)

Recommended model: Sonnet (runs the live command and checks the output).

## Test strategy

Unit tests with a fake Gemini client (scripted answers, a Gemini name) and the committed files: no network, no cost. The live run itself is done once by hand with the key from `.env`.

## Acceptance criteria

### LS Live samples
- **AC-LS1** Given the four committed samples, when read, then each names a Gemini model in its json and its log, never the offline script. *Test: `unit/test_live_samples`*
- **AC-LS2** Given one case and a model client, when saved, then `<case>.json` and `<case>.txt` are written with the model name and no clock prefix. *Test: `unit/test_live_samples`*
- **AC-LS3** Given a case name, when regenerated, then only that case runs with a fresh client; an unknown name exits 2. *Test: `unit/test_live_samples`*
- **AC-LS4** Given a case, when the journey or the deck is built, then it reads the committed sample and shows its model. *Test: `unit/test_live_samples`, `unit/test_answer_deck`*
- **AC-LS5** Given `scripts/dev.sh samples`, when run, then it calls the live regeneration, and the run guide explains it. *Test: `unit/test_live_samples`*
- **AC-LS6** Given a case whose saved result already exists, when `scripts/dev.sh samples` runs, then that case is skipped with no model call. *Test: `unit/test_live_samples` (skip when saved)*
- **AC-LS7** Given `--force`, when `scripts/dev.sh samples` runs, then a case with a saved result is rerun and its files are overwritten. *Test: `unit/test_live_samples` (--force reruns)*
- **AC-LS8** Given `scripts/dev.sh test`, `scripts/dev.sh check`, CI or the deck build, when run, then no live Gemini call is made. *Test: `unit/test_live_samples` (nothing live runs under dev.sh test)*
- **AC-LS9** Given the run guide, when read, then it gives the samples command, the cost per run and the skip rule. *Test: `unit/test_dev_guide`*

## Findings from a trial live run

All four stay on the same outcome as the old scripts (status), with small differences, to keep as they come: severity is Medium for `clean` (was Low) and High for `rollback_fails` (was Critical); `clean` and `flaky_tools` took 7 steps (was 8). In `injection`, Gemini ignored the planted instruction.

## Tasks

- [ ] Tests first
- [ ] Skip rule and `--force` tests in `tests/unit/test_live_samples.py`
- [ ] Live samples, command, guide
- [ ] `VERSION` 0.60.0, `CHANGELOG.md`, ACs name their tests
