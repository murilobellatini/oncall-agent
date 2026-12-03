---
type: ADR
title: 0011 Gemini Flash behind one generate()
---
# 0011 Gemini Flash behind one generate()

**Status:** Accepted | **Date:** 2026-12-02

## Context
The agent needs a cheap, fast model with good function calling.

## Decision
Use Gemini Flash (free tier, native function calling) behind one `generate()` method. Rejected: binding the loop to one vendor SDK.

## Consequences
- Swapping the model is a one-file change.
- Free-tier limits apply (see 0009).
