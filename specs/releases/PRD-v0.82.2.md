---
type: PRD
title: PRD v0.82.2 Paged person out of the diagram
release: v0.82.2
version: 0.82.2
issue: 150
spec: SPEC-v0.82.2.md
status: in-progress
---
# PRD v0.82.2: Paged person out of the diagram

**Issue:** [#150](https://github.com/murilobellatini/oncall-agent/issues/150) | **Version:** 0.82.2 | **SPEC:** [SPEC-v0.82.2](SPEC-v0.82.2.md)

**Problem:** the containers diagram shows a person receiving the page and the report. Nobody does: `page_oncall` only writes a record to the sim world.
**Goal:** the diagram says what the code does.

## Scope

- `c4-containers` diagram and its text; the deployment diagram is unchanged.

**Out of scope:** any code change.

## Tasks

- [x] Test first
- [x] Diagram, `VERSION` 0.82.2, `CHANGELOG.md`

## Spec

Criterion PD1.1 in [SPEC-v0.82.2](SPEC-v0.82.2.md).

## Acceptance

Open the architecture modal, tab Containers: [diagram](https://github.com/murilobellatini/oncall-agent/blob/main/docs/assets/diagrams/dark/c4-containers.svg) (owner).

## Evidence

`tests/unit/test_answer_deck.py`.
