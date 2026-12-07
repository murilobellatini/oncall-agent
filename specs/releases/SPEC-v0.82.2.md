---
type: Spec
title: SPEC v0.82.2 Paged person out of the diagram
release: v0.82.2
version: 0.82.2
issue: 150
prd: PRD-v0.82.2.md
status: in-progress
---
# SPEC v0.82.2: Paged person out of the diagram

**Issue:** [#150](https://github.com/murilobellatini/oncall-agent/issues/150) | **Version:** 0.82.2 | **PRD:** [PRD-v0.82.2](PRD-v0.82.2.md)

## Test strategy

One unit test reads the diagram text. No network.

## Acceptance criteria

### PD1 The page is a record
- **AC-PD1.1** Given the containers diagram, then it shows no person paged, says page records go to the sim world and no one is paged for real. *Test: `unit/test_answer_deck`*

## Tasks

- [x] Tests first
- [x] Diagram, `VERSION` 0.82.2, `CHANGELOG.md`
