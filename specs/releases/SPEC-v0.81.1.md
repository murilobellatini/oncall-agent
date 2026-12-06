---
type: Spec
title: SPEC v0.81.1 Sequence diagrams
release: v0.81.1
version: 0.81.1
issue: 177
prd: PRD-v0.81.1.md
status: in-progress
---
# SPEC v0.81.1: Sequence diagrams

**Issue:** [#177](https://github.com/murilobellatini/oncall-agent/issues/177) | **Version:** 0.81.1 | **PRD:** [PRD-v0.81.1](PRD-v0.81.1.md)

Recommended model: Sonnet.

## Test strategy

One unit test reads `docs/sequences.md` and greps the code. No network, no cost, no live model. Each diagram was written from the source files it shows.

## Acceptance criteria

### SD1 Sequence diagrams
- **AC-SD1.1** Given the page, then it holds seven mermaid `sequenceDiagram` blocks of at most 12 participants. *Test: `unit/test_sequence_docs`*
- **AC-SD1.2** Given the participants, then each name is a class, module, function or script found in `src/`, `run.py` or `scripts/`. *Test: `unit/test_sequence_docs`*
- **AC-SD1.3** Given the page, then its relative links resolve, and the docs index and architecture page link it. *Test: `unit/test_sequence_docs`*

## Tasks

- [x] Tests first
- [x] Page, links, `VERSION` 0.81.1, `CHANGELOG.md`

## Evidence

`tests/unit/test_sequence_docs.py`.
