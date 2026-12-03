---
type: ADR
title: 0006 Rollback before restart
---
# 0006 Rollback before restart

**Status:** Accepted | **Date:** 2026-12-02

## Context
A restart hides a memory leak. It looks fixed, then the leak returns.

## Decision
When a deploy is the likely cause, roll back first and restart only if that does not help. Rejected: restart first.

## Consequences
- Scenario `rollback_fails` shows the leak returning after a restart.
- Slower when a restart would have been enough.
