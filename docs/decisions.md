---
type: Documentation
title: Decisions (considered and rejected)
---
# Decisions (considered and rejected)

Format: context, decision, why, what I gave up.

| # | Decision | Rejected | Why | Cost |
|---|---|---|---|---|
| 1 | Raw tool-calling loop over HTTP | LangGraph, ADK, SDK | The loop is the thing I must explain and change live. Nothing hidden. | I write retries and history handling myself (about 60 lines). |
| 2 | One agent | Planner/executor, multi-agent | 12-step problem. Handoffs add tokens and failure modes. | Less parallel investigation. |
| 3 | Guardrails in code (`safety/`) | Prompt-only rules | A prompt is a request. A prompt-injected model ignores it. Code does not. | Policy must be maintained as data. |
| 4 | Harness verifies outcome from metrics | Trust the model's "fixed" | Partial recovery looks like success. Metrics do not lie. | Fixed settle time (3 min simulated). |
| 5 | Harness writes timeline, actions, status | Model writes the whole report | The model cannot forge its audit trail. | Two sources to merge. |
| 6 | Rollback before restart | Restart first | Restart hides a leak. Scenario `rollback_fails` shows it returns. | Slower when a restart would have been enough. |
| 7 | Page is a floor: unhealthy, low confidence, or no report forces a page | Page only when the model asks | Models under-escalate. Pager noise is cheaper than a silent outage. | Some extra pages. |
| 8 | Rationale is a required argument on every tool | Free-text "thinking" | Reasoning is guaranteed printed and logged, even when the model is terse. | Few extra tokens per call. |
| 9 | Model fallback chain | Single pinned model | Free-tier models return 503 under load. Resilience over purity. | Run-to-run model variance, recorded in `meta`. |
| 10 | Deterministic sim with scenarios | Mocks inside tests only | The same world powers the demo, tests and a future eval harness. | Sim is a simplification of reality. |

## Assumptions
- Previous version is known-good; rollback needs no data migration undo.
- Healthy means the four alert metrics are back inside SLO.
- The agent holds a service account with only these tools.
- One incident at a time.

## Out of scope (and how I would add it)
- Concurrent incidents: one agent per incident plus a lease on mutating tools per service.
- Learning from past incidents: retrieval over reports as a read tool.
- Real approvals: `approver` hook already exists; wire to chat or ticketing.
