---
type: Spec
title: SPEC v0.79.8 Tidy README and run guide
release: v0.79.8
version: 0.79.8
issue: 160
prd: PRD-v0.79.8.md
status: in-progress
---
# SPEC v0.79.8: Tidy README and run guide

**Issue:** [#160](https://github.com/murilobellatini/oncall-agent/issues/160) | **Version:** 0.79.8 | **PRD:** [PRD-v0.79.8](PRD-v0.79.8.md)

Recommended model: Sonnet.

## Test strategy

One unit test reads the three pages as text. No network, no cost.

## Acceptance criteria

### DT1 Tidy docs
- **AC-DT1.1** Given the README quick start, then it runs through `scripts/dev.sh` as the handbook does and links the handbook and the run guide. *Test: `unit/test_docs_tidy`*
- **AC-DT1.2** Given the README, then the SDD chart sits in a collapsed accordion. *Test: `unit/test_docs_tidy`*
- **AC-DT1.3** Given the run guide, then it is grouped in collapsed accordions, links the handbook and keeps all 28 command blocks. *Test: `unit/test_docs_tidy`*

## Tasks

- [x] Tests first
- [x] Docs, `VERSION` 0.79.8, `CHANGELOG.md`

## Evidence

`tests/unit/test_docs_tidy.py`.
