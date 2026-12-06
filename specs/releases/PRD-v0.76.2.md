---
type: PRD
title: PRD v0.76.2 Main failures reach the backlog
release: v0.76.2
version: 0.76.2
issue: 145
spec: SPEC-v0.76.2.md
status: in-progress
backfilled: false
---
# PRD v0.76.2: Main failures reach the backlog

**Issue:** [#145](https://github.com/murilobellatini/oncall-agent/issues/145) | **Version:** 0.76.2 | **SPEC:** [SPEC-v0.76.2](SPEC-v0.76.2.md)

**Problem:** pull requests skip the browser tests, so a red run on `main` goes unseen. The deck table test failed there after #137, and `gh pr edit` fails in the merge queue with gh 2.46.
**Goal:** a red `main` run becomes one backlog card within the run, and the phone deck and the queue label work.

## Scope

- The queue sets and clears `needs-fix` through the REST labels API, not `gh pr edit`.
- On a phone the "Model" column no longer covers "Gate".
- A failed run on `main` opens one backlog issue (title, run link, Priority 2, Package Delivery), once per run id.
- The issue skill says browser tests run only after the merge.

**Out of scope:** fixing other red tests; changing who moves cards.

## Tasks

- [x] Tests first
- [x] Queue label, deck CSS, CI step and script, issue skill, `VERSION`, `CHANGELOG.md`

## Spec

Criteria MF1 to MF4 in [SPEC-v0.76.2](SPEC-v0.76.2.md).

## Acceptance

A forced failure on `main` creates one card; the phone table test passes on a `main` run.

## Evidence

Filled at release.
