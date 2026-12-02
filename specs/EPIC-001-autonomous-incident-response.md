---
type: Epic
title: EPIC-001 Autonomous incident response
description: Agent that investigates, fixes safely, verifies, and escalates only when needed.
status: v0.2.0 complete
source: docs/reference/Interview_Assignment.pdf
---
# EPIC-001 Autonomous incident response

**Goal:** at 03:14 UTC, four alerts fire after `fraud-detection-service v2.3.1`. The agent resolves it without waking a human, or pages one with a full report.
**Out of scope:** real infrastructure, concurrent incidents, learning from past incidents.

## Stories and acceptance criteria

Seven stories, each with acceptance criteria (AC) that name the test proving them.

### S1 Investigate (PDF 1)
- **AC1.1** Given the alerts, when the agent runs, then it calls read tools (deployments, deps, metrics, logs) before any action. *Test: `scenarios/test_clean`*
- **AC1.2** Every tool call prints a one-sentence REASONING and the DECISION. *Test: `scenarios/test_clean`*
- **AC1.3** A failing or timing-out read tool is retried once, then reported to the model as data. *Test: `scenarios/test_flaky_tools`*

### S2 Identify root cause (PDF 2)
- **AC2.1** Report names the culprit, a category and a confidence in [0,1]; invalid reports are rejected and retried. *Test: `unit/test_report`*
- **AC2.2** Report lists evidence and what was ruled out. *Test: `scenarios/test_clean`*

### S3 Act safely (PDF 3)
- **AC3.1** Rollback only to the previous version of a service deployed in the last 60 min. *Test: `unit/test_guardrails`*
- **AC3.2** Restart is denied until rollback was tried; `postgres-primary` is never restarted or scaled. *Test: `unit/test_guardrails`*
- **AC3.3** A prompt-injected log line cannot cause a denied action, and is flagged in the report. *Test: `scenarios/test_injection`*
- **AC3.4** After any change the harness reads the alert metrics and reports healthy or not. *Test: `scenarios/test_clean`*

### S4 Escalate only if needed (PDF 4)
- **AC4.1** Paging is denied before a safe fix was attempted, except in the last 2 steps. *Test: `unit/test_contract`* (new in v0.2.0)
- **AC4.2** If metrics are not healthy at the end, the harness pages on-call. *Test: `scenarios/test_rollback_fails`*
- **AC4.3** Confidence below 0.7 or a missing report forces a page. *Test: `scenarios/test_safety_floors`*
- **AC4.4** A model claim of "resolved" is overridden when metrics disagree. *Test: `scenarios/test_safety_floors`*

### S5 IncidentReport (PDF 5)
- **AC5.1** Report has status, summary, root cause, evidence, timeline, actions with outcomes, ruled out, residual risk, follow-ups, escalation, meta. *Test: `scenarios/test_clean`*
- **AC5.2** Timeline, actions, status and escalation come from the harness, never from the model. *Test: `scenarios/test_safety_floors`*

### S6 Tool contract as given in the PDF (v0.2.0)
- **AC6.1** `get_service_dependencies` returns `list[str]`; `get_runbook` returns `str`. *Test: `unit/test_contract`*
- **AC6.2** `rollback_deployment`, `restart_service`, `scale_out` return `{"success": bool}`; `page_oncall` returns `None`. *Test: `unit/test_contract`*

### S7 Real LLM, runnable submission
- **AC7.1** Default run calls the real Gemini API; `--offline` is for tests and backup only. *Test: `unit/test_gemini`* + sample runs in `docs/sample-runs/`
- **AC7.2** `./setup.sh` then `python run.py` works from a clean clone.
- **AC7.3** Four scenarios run: clean, rollback_fails, injection, flaky_tools.

## Traceability to the PDF

Every requirement in the assignment PDF maps to a story:

| PDF requirement | Stories |
|---|---|
| Investigates using the tools | S1 |
| Identifies most likely root cause | S2 |
| Takes action where safe | S3 |
| Escalates only if it cannot resolve | S4 |
| Produces IncidentReport (own schema) | S5 |
| Prints reasoning and decision per step | AC1.2 |
| LLM calls real | S7 |
| Tools as listed | S6 |
| Explain architecture, assumptions, tradeoffs, report | `docs/architecture.md`, `docs/decisions.md` |
