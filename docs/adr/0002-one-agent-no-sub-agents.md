---
type: ADR
title: 0002 One agent, no sub-agents
---
# 0002 One agent, no sub-agents

**Status:** Accepted | **Date:** 2026-12-02

## Context
The problem is about 12 steps. Handoffs add tokens and failure modes.

## Decision
Run one agent. Rejected: planner/executor and multi-agent.

## Consequences
- Less parallel investigation.
- Sub-agents would help when many services must be checked at once: one read-only investigator per service, all behind the same Guard, merged by the main loop. That is a candidate for a later spec, not a need today.
