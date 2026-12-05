---
type: PRD
title: PRD v0.67.0 Benchmark real runs against golden
release: v0.67.0
version: 0.67.0
issue: 115
spec: SPEC-v0.67.0.md
status: draft
backfilled: false
---
# PRD v0.67.0: Benchmark real runs against golden

**Issue:** [#115](https://github.com/murilobellatini/oncall-agent/issues/115) | **Version:** 0.67.0 | **SPEC:** [SPEC-v0.67.0](SPEC-v0.67.0.md) | **ADR:** [0015](../../docs/adr/0015-benchmark-in-files-no-tracking-tool.md)

**Problem:** we have one live run per model and case ([#111](https://github.com/murilobellatini/oncall-agent/issues/111)) and a golden scripted run per case, but nothing compares them. One run says nothing about reliability, and the deck cannot say which model to trust with the first shift.
**Goal:** rules decide, an advisory judge comments: 3 models x 2 scenarios x 5 runs (30 runs, 26 new) compared with the golden truth by one function; a table and a recommended model chosen by a written rule; the same comparison in an Evaluation tab of every journey report.

## Scope

- One shared compare function: golden run vs any run, per metric pass or fail with both values.
- `scripts/dev.sh benchmark [--model M] [--case C] [--runs N] [--force]`: by hand only, saves every run, skips saved ones, records failures, reuses key rotation.
- `docs/benchmark/summary.json` (the deck reads it) and `docs/benchmark.md` (model by metric, pass rate over N, spread, recommended model and rule).
- `--judge` (off by default): one advisory score 1 to 5 for reasoning quality by a different model, fixed rubric, temperature 0, golden as reference, saved and skipped; the table shows the score and its agreement with the rules.
- An Evaluation tab in every journey report page: the run vs its golden, or how to create a golden.
- `scripts/dev.sh golden <case> --from <run>`: a golden from a run, which counts only once the owner marks it approved.
- ADR 0015 (no tracking tool) and a block in `docs/run-it-yourself.md`.

**Out of scope:** more scenarios in the benchmark (default `clean` and `rollback_fails`, a follow-up issue adds the rest), the judge deciding pass or fail, any external service, running the benchmark in tests, CI, hooks or the deck build, the deck slides themselves (the deck card reads `summary.json`).

## Tasks

- [ ] Compare function and its tests
- [ ] Benchmark runner, summary and table, with fakes
- [ ] Advisory judge, rubric and the agreement rate, with a fake judge
- [ ] Evaluation tab and `golden --from`
- [ ] `dev.sh benchmark`, guide block, ADR 0015 accepted
- [ ] Run the benchmark by hand, commit runs, summary and table
- [ ] Bump `VERSION`, `CHANGELOG.md`

## Spec

Criteria ids in [SPEC-v0.67.0](SPEC-v0.67.0.md) (BM1 to BM7). Same issue and version as this PRD.

## Acceptance

All criteria in the SPEC pass in the traceability report; the owner reads `docs/benchmark.md` and ADR 0015.

## Evidence

Filled at release: tests, CI run, links to release notes and traceability.
