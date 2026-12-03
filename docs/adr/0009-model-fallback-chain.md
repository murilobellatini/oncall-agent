---
type: ADR
title: 0009 Model fallback chain
---
# 0009 Model fallback chain

**Status:** Accepted | **Date:** 2026-12-02

## Context
Free-tier models return 503 under load. Resilience beats purity.

## Decision
Try a chain of models in order. Rejected: a single pinned model.

## Consequences
- Run-to-run model variance, recorded in `meta`.
