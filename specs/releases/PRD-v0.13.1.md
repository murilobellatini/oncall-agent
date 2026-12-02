---
type: PRD
title: PRD v0.13.1 The nine tools on one page
release: v0.13.1
spec: AC-T1
status: shipped
issue: 27
backfilled: false
---
# PRD v0.13.1: The nine tools on one page

**Issue:** [#27](https://github.com/murilobellatini/oncall-agent/issues/27)

**Problem:** the nine tools are described across code, a diagram and a table inside a collapsed block, so a reader cannot see them at a glance.
**Goal:** one page with one table covering all nine tools, linked from the README and the slides.

## Scope

- `docs/tools.md`: tool, what it does, returns, assumption, guard, derived from the registry and tool code
- Links from the README and the Solution slide
- A test that the page lists every registered tool and is linked

**Out of scope:** changing any tool or guard.

## Tasks

- [x] Write `docs/tools.md`
- [x] Link it from README and slides
- [x] Test AC-T1.1 and AC-T1.2

## Spec

AC-T1.1, AC-T1.2 in [SPEC](../SPEC.md).

## Acceptance

AC-T1.1 and AC-T1.2; the slide budget check stays green.

## Evidence

Filled at release.
