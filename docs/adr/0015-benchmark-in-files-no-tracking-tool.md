---
type: ADR
title: 0015 Benchmark in files, no tracking tool
---
# 0015 Benchmark in files, no tracking tool

**Status:** Proposed | **Date:** 2026-12-05 | **Issue:** [#115](https://github.com/murilobellatini/oncall-agent/issues/115)

## Context
The benchmark compares 3 Gemini models on 2 scenarios, 5 runs each: 30 runs, about 1 MB of JSON, one person, run by hand a few times. Experiment trackers (Weights and Biases, MLflow, Langfuse and the like) exist for this job at a larger size.

## Decision
Keep every run as a JSON file in the repo (`docs/benchmark/runs/<model>/<case>/<n>.json`), one compare function in code, and a generated `summary.json` and `docs/benchmark.md`. Git is the history, the pull request is the review, the deck reads the summary. An optional LLM judge (`--judge`, another model, fixed rubric) adds one advisory score per run, saved next to it; it never decides pass or fail. Rejected: Weights and Biases or a similar tracker (an account, a key, a network call and a second place to look, for 30 runs that fit in one table); a self-hosted tracker (a service to run on the Pi for one table).

## Consequences
- No charts over time, no run search, no team dashboard; the table and `git log` are the history.
- Zero cost, works offline, every number in the deck is traceable to a file.
- Revisit when one of these is true: more than about 500 runs or 10 scenarios, more than one person running benchmarks, prompts or parameters swept as experiments, or runs compared across weeks of model drift. Then pick a tracker in a new ADR.
