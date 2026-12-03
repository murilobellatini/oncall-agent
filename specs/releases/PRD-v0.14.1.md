---
type: PRD
title: PRD v0.14.1 Deck owner feedback, round 1
release: v0.14.1
spec: AC-D4
status: in progress
issue: 21
backfilled: false
---
# PRD v0.14.1: Deck owner feedback, round 1

**Issue:** [#21](https://github.com/murilobellatini/oncall-agent/issues/21)

**Problem:** the owner presents the deck to two interviewers and got lost on several slides; someone new cannot follow it.
**Goal:** a deck a newcomer follows without help: recap first, plain wording, tooltips for terms, a C4 view of what starts a run, a readable run view.

## Scope

- Recap slide first; the five asks merged into it, six main slides kept
- C4 container diagram (entry point, triggers, hosting) and links to the tool stubs
- One glossary in `scripts/make_deck.py`, tooltips on hover, focus and tap
- Plain wording for the page decision, the no-page-before-a-fix rule, rules in code, model versus harness
- Scenario labels; run view with navigation, step colour legend from data, full text
- Landing page button to the reports and logs

**Out of scope:** changing the agent or its log format (typed steps are [#55](https://github.com/murilobellatini/oncall-agent/issues/55)).

## Tasks

- [x] AC-D4.x in SPEC, each with its test
- [x] Recap slide and plain wording
- [x] C4 diagram and tool stub links
- [x] Glossary and tooltips
- [x] Scenario labels
- [x] Run view navigation, legend, full text
- [x] Landing page button
- [x] Screenshots checked at desktop and phone width

## Spec

AC-D4.1 to AC-D4.8 in [SPEC](../SPEC.md).

## Acceptance

All AC-D4 criteria; the slide budget check passes.

## Evidence

Tests `unit/test_answer_deck` and `e2e/test_deck`, CI on the PR.
