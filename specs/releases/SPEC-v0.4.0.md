---
type: Spec
title: SPEC v0.4.0 The agentic loop and the single-agent decision
release: v0.4.0
version: 0.4.0
prd: PRD-v0.4.0.md
status: done
backfilled: true
---
# SPEC v0.4.0: The agentic loop and the single-agent decision

**PRD:** [PRD-v0.4.0](PRD-v0.4.0.md) | **Version:** 0.4.0. Moved here from the former single `specs/SPEC.md`; ids did not change.

## Test strategy

Every criterion names its test. Tests run locally with fakes: no network, no cost.

## Acceptance criteria

### S8 The agentic loop
The agent is a tool-calling loop: the model reasons, calls a tool, observes the result, and repeats until it reports.
- **AC8.1** The loop never exceeds the step budget. *Test: `scenarios/test_loop`*
- **AC8.2** In the last two steps the model may only call `submit_report` or `page_oncall`. *Test: `scenarios/test_loop`*
- **AC8.3** A denied call is returned to the model with the reason, so it can adapt. *Test: `scenarios/test_loop`*

### S9 One agent, nine tools, no sub-agents
At 12 steps one agent is enough; sub-agents would add tokens and failure modes (decision 2 in `docs/decisions.md`).
- **AC9.1** The allowlist is exactly the nine assignment tools; none spawns another agent. *Test: `unit/test_tool_allowlist`*
- **AC9.2** The model sees those nine tools plus `submit_report`, nothing else. *Test: `unit/test_tool_allowlist`*

## Tasks

- [x] Loop tests for the step budget, the last two steps and denials (S8)
- [x] Allowlist test: nine tools, no sub-agents (S9)
