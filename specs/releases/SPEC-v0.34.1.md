---
type: Spec
title: SPEC v0.34.1 Ways diagram tells the truth
release: v0.34.1
version: 0.34.1
issue: 48
prd: PRD-v0.34.1.md
status: done
---
# SPEC v0.34.1: Ways diagram tells the truth

**Issue:** [#48](https://github.com/murilobellatini/oncall-agent/issues/48) | **Version:** 0.34.1 | **PRD:** [PRD-v0.34.1](PRD-v0.34.1.md)

Adds to AC-W3.1 of the ways diagram. Format: `**AC-id** text. *Test: `file`*`.

## Test strategy

- One unit test, no network, no cost.

## Acceptance criteria

- **AC-W3.1b** Given the diagram shows the card and issue moves, when the workflows are read, then `sync_board.py` (which applies the close gate) runs in one. *Test: `unit/test_ways_diagram`*

## Tasks

- [x] Test, workflow step, version, changelog
