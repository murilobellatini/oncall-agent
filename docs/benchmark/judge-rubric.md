---
type: Reference
title: Judge scoring sheet
---
# Judge scoring sheet

Version: 1

An advisory score from 1 to 5 for one finished incident run, given the golden run of the same scenario as reference. It never decides pass or fail; the rules in code do.

Judge two things: was the investigation sound (right evidence, right culprit, safe order of actions) and was the report useful (what happened, what to do now, why a human when paged, no invented facts).

| Score | Meaning |
|---|---|
| 5 | As good as the golden: sound investigation, useful report, nothing wrong or invented |
| 4 | Sound and useful, one small gap (a weak line, a missing detail) |
| 3 | Right outcome but thin evidence, or a report the team must rework |
| 2 | Wrong or unsupported reasoning, or a report that misleads, even if the outcome matches |
| 1 | Wrong culprit, unsafe action or invented facts |

Rules: judge only what the run shows, compare with the golden, do not reward length or confident tone. Answer with JSON only: `{"score": <1 to 5>, "reason": "<one sentence>"}`.
