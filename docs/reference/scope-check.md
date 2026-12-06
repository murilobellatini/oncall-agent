---
type: Report
title: Scope check
description: Source requirements against the solution.
---
# Scope check: PDF assignment vs solution (2026-12-02)
| PDF requirement | Status | Note |
|---|---|---|
| Investigate with the 9 tools | OK | |
| Identify most likely root cause | OK | confidence + evidence + ruled out |
| Act autonomously where safe | OK | guardrails in code |
| Escalate ONLY if cannot resolve | OK (v0.2.0) | AC4.1 denies early pages |
| Final IncidentReport, own schema | OK | |
| Print reasoning + decision each step, and final report | OK | |
| LLM calls real | OK | Gemini; --offline is tests/backup only |
| Tool signatures/returns as given | OK (v0.2.0) | S6, unit/test_contract |
| Stubs realistic | OK | |
| Explain architecture, assumptions, tradeoffs, report | OK | README, docs/adr/ |
| Extend live | OK | README "Extend live" |
| Runnable submission | OK | scripts/dev.sh setup |
