---
type: Documentation
title: Decisions (considered and rejected)
---
# Decisions (considered and rejected)


Ten choices shaped the design, each with the option I rejected, the reason and what it costs.

1. **Raw tool-calling loop over HTTP.** Rejected LangGraph, ADK and SDKs.
   - Why: the loop is the thing I must explain and change live. Nothing hidden.
   - Cost: I write retries and history handling myself (about 60 lines).
2. **One agent.** Rejected planner/executor and multi-agent.
   - Why: a 12-step problem. Handoffs add tokens and failure modes.
   - Cost: less parallel investigation.
3. **Guardrails in code (`safety/`).** Rejected prompt-only rules.
   - Why: a prompt is a request. A prompt-injected model ignores it. Code does not.
   - Cost: policy must be maintained as data.
4. **Harness verifies outcome from metrics.** Rejected trusting the model's "fixed".
   - Why: partial recovery looks like success. Metrics do not lie.
   - Cost: fixed settle time (3 min simulated).
5. **Harness writes timeline, actions, status.** Rejected the model writing the whole report.
   - Why: the model cannot forge its audit trail.
   - Cost: two sources to merge.
6. **Rollback before restart.** Rejected restart first.
   - Why: restart hides a leak. Scenario `rollback_fails` shows it returns.
   - Cost: slower when a restart would have been enough.
7. **Page is a floor.** Unhealthy, low confidence, or no report forces a page. Rejected paging only when the model asks.
   - Why: models under-escalate. Pager noise is cheaper than a silent outage.
   - Cost: some extra pages.
8. **Rationale is a required argument on every tool.** Rejected free-text "thinking".
   - Why: reasoning is guaranteed printed and logged, even when the model is terse.
   - Cost: few extra tokens per call.
9. **Model fallback chain.** Rejected a single pinned model.
   - Why: free-tier models return 503 under load. Resilience over purity.
   - Cost: run-to-run model variance, recorded in `meta`.
10. **Deterministic sim with scenarios.** Rejected mocks inside tests only.
    - Why: the same world powers the demo, tests and a future eval harness.
    - Cost: the sim is a simplification of reality.

## Assumptions

Four assumptions hold for this version.

- Previous version is known-good; rollback needs no data migration undo.
- Healthy means the four alert metrics are back inside SLO.
- The agent holds a service account with only these tools.
- One incident at a time.

## Out of scope (and how I would add it)

Three things are left out, each with a known path.

- Concurrent incidents: one agent per incident plus a lease on mutating tools per service.
- Learning from past incidents: retrieval over reports as a read tool.
- Real approvals: `approver` hook already exists; wire to chat or ticketing.

## Would sub-agents help?

Not at 12 steps. They would help when many services must be investigated in parallel: one read-only investigator per service, all behind the same Guard, merged by the main loop. That is a candidate for a next spec item, not a need today.
