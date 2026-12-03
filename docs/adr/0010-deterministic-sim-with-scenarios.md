---
type: ADR
title: 0010 Deterministic sim with scenarios
---
# 0010 Deterministic sim with scenarios

**Status:** Accepted | **Date:** 2026-12-02

## Context
The same world should power the demo, the tests and a future eval harness.

## Decision
Build one deterministic sim with named scenarios. Rejected: mocks inside tests only.

## Consequences
- The sim is a simplification of reality.
