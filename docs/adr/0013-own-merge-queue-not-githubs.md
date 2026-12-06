---
type: ADR
title: 0013 Own merge queue, not GitHub's
---
# 0013 Own merge queue, not GitHub's

**Status:** Accepted | **Date:** 2026-12-03 | **Issue:** [#70](https://github.com/murilobellatini/oncall-agent/issues/70)

## Context
GitHub's [merge queue](https://docs.github.com/en/enterprise-cloud@latest/pull-requests/how-tos/merge-and-close-pull-requests/merging-a-pull-request-with-a-merge-queue) needs an organization-owned public repo or Enterprise Cloud; this repo is user-owned, private, free plan, and `main` is unprotected.

## Decision
`scripts/board/merge_queue.py` run by a workflow: first in first out, one squash merge per run, conflicts and red PRs labelled `needs-fix` for an agent. Rejected: GitHub's queue (needs an organization move), merging by hand (agents wait).

## Consequences
- Nothing enforces it: a human can still bypass the queue on an unprotected `main`.
- No merge trains; one PR is tested at a time.
- If the repo moves to an organization, replace it with GitHub's queue and a ruleset.
