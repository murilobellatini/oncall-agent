---
type: ADR
title: 0007 Page is a floor
---
# 0007 Page is a floor

**Status:** Accepted | **Date:** 2026-12-02

## Context
Models under-escalate. Pager noise is cheaper than a silent outage.

## Decision
Unhealthy, low confidence or no report forces a page. Rejected: paging only when the model asks.

## Consequences
- Some extra pages.
