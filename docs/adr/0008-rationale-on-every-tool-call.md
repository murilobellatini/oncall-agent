---
type: ADR
title: 0008 Rationale on every tool call
---
# 0008 Rationale on every tool call

**Status:** Accepted | **Date:** 2026-12-02

## Context
Reasoning must be printed and logged, even when the model is terse.

## Decision
`rationale` is a required argument on every tool. Rejected: free-text "thinking".

## Consequences
- A few extra tokens per call.
