---
type: Documentation
title: Architecture decision records
---
# Architecture decision records

Each decision is one short file with status, context, decision and consequences. Rejected options sit in Decision. A changed decision is a new ADR; the old one becomes `Superseded by NNNN`. New ones start from [TEMPLATE.md](TEMPLATE.md).

| # | Title | Status |
|---|---|---|
| 0001 | [Raw tool-calling loop, no framework](0001-raw-tool-calling-loop.md) | Accepted |
| 0002 | [One agent, no sub-agents](0002-one-agent-no-sub-agents.md) | Accepted |
| 0003 | [Guardrails in code](0003-guardrails-in-code.md) | Accepted |
| 0004 | [Harness verifies the outcome](0004-harness-verifies-the-outcome.md) | Accepted |
| 0005 | [Harness writes timeline, actions, status](0005-harness-writes-the-audit-trail.md) | Accepted |
| 0006 | [Rollback before restart](0006-rollback-before-restart.md) | Accepted |
| 0007 | [Page is a floor](0007-page-is-a-floor.md) | Accepted |
| 0008 | [Rationale on every tool call](0008-rationale-on-every-tool-call.md) | Accepted |
| 0009 | [Model fallback chain](0009-model-fallback-chain.md) | Accepted |
| 0010 | [Deterministic sim with scenarios](0010-deterministic-sim-with-scenarios.md) | Accepted |
| 0011 | [Gemini Flash behind one generate()](0011-gemini-flash-behind-generate.md) | Accepted |
| 0012 | [Build a small loop, do not adopt a product](0012-build-a-small-loop-do-not-adopt.md) | Accepted |
| 0013 | [Own merge queue, not GitHub's](0013-own-merge-queue-not-githubs.md) | Accepted |
| 0014 | [Incident report journey](0014-incident-report-journey.md) | Proposed |
| 0015 | [Benchmark in files, no tracking tool](0015-benchmark-in-files-no-tracking-tool.md) | Accepted |

## Assumptions

Four assumptions hold for this version.

- Previous version is known-good; rollback needs no data migration undo.
- Healthy means the four alert metrics are back inside SLO.
- The agent holds a service account with only these tools.
- One incident at a time.

## Out of scope

Three things are left out, each with a known path.

- Concurrent incidents: one agent per incident plus a lease on mutating tools per service.
- Learning from past incidents: retrieval over reports as a read tool.
- Real approvals: `approver` hook already exists; wire to chat or ticketing.
