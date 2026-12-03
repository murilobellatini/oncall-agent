---
type: ADR
title: 0005 Harness writes timeline, actions, status
---
# 0005 Harness writes timeline, actions, status

**Status:** Accepted | **Date:** 2026-12-02

## Context
The model must not be able to forge its audit trail.

## Decision
The harness writes timeline, actions and status. The model writes the rest. Rejected: the model writing the whole report.

## Consequences
- Two sources to merge into one report.
