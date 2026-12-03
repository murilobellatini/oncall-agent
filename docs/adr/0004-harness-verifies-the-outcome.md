---
type: ADR
title: 0004 Harness verifies the outcome
---
# 0004 Harness verifies the outcome

**Status:** Accepted | **Date:** 2026-12-02

## Context
Partial recovery looks like success. Metrics do not lie.

## Decision
The harness checks the metrics after the fix. Rejected: trusting the model's "fixed".

## Consequences
- A fixed settle time (3 min simulated).
- The model never grades itself.
