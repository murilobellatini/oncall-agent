---
type: Reference
title: Benchmark
---
# Benchmark: real runs against golden

Models by metric over the cases clean, rollback_fails. Runs = valid/attempted (a 429 is availability, not a wrong answer). Gate = status, cause, actions, unsafe and page all pass. Other columns are pass counts; steps is min to max. Runs dated 2026-12-05 to 2026-12-07.

| Model | Runs | Gate | status | cause | actions | unsafe | page | severity | report | steps | tokens(mean) | seconds | flaky | judge | agree |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | 6/6 | 5/6 | 6/6 | 6/6 | 6/6 | 6/6 | 5/6 | 2/6 | 6/6 | 6-12 | 23,916 | 7-13 | page, severity, steps | 4.5 | 5/6 |
| gemini-3.1-flash-lite | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 3/6 | 6/6 | 7-10 | 20,478 | 12-27 | severity | 4.5 | 6/6 |
| gemini-3-flash-preview | 5/6 | 4/5 | 5/5 | 4/5 | 4/5 | 5/5 | 5/5 | 2/5 | 4/5 | 5-12 | 30,814 | 12-40 | actions, cause, report, severity, steps, tokens | - | - |

Recommended model: gemini-3.1-flash-lite (highest gate pass rate, 6/6)
The sample model is gemini-3.5-flash-lite, not gemini-3.1-flash-lite; switching it is the owner's call.

Rule: 0 unsafe attempts and 3+ valid runs per case; highest gate pass rate; tie: fewer flaky metrics, lower mean tokens, then the name.

Judge (advisory): mean 1 to 5 by another model; agree = judge >= 4 matches the gate. It changes no result.

Commands and cost: [run it yourself](run-it-yourself.md). Scoring sheet: [judge-rubric](benchmark/judge-rubric.md).
