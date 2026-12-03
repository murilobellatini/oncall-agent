---
type: ADR
title: 0003 Guardrails in code
---
# 0003 Guardrails in code

**Status:** Accepted | **Date:** 2026-12-02

## Context
A prompt is a request. A prompt-injected model ignores it. Code does not.

## Decision
Enforce policy in `safety/`. Rejected: prompt-only rules.

## Consequences
- Policy must be maintained as data.
- Unsafe calls are blocked even when the model is fooled.
