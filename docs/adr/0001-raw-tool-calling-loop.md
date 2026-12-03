---
type: ADR
title: 0001 Raw tool-calling loop, no framework
---
# 0001 Raw tool-calling loop, no framework

**Status:** Accepted | **Date:** 2026-12-02

## Context
The loop is the thing I must explain and change live. Frameworks hide it.

## Decision
Call the model over HTTP in a plain loop. Rejected: LangGraph, ADK and SDKs.
The same `generate()` seam also serves the model choice (see 0011).

## Consequences
- I write retries and history handling myself (about 60 lines).
- Nothing is hidden, so the loop is easy to change live.
