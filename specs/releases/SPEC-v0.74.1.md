---
type: Spec
title: Spec v0.74.1 Presentation handbook
release: v0.74.1
version: 0.74.1
issue: 139
prd: PRD-v0.74.1.md
status: in-progress
---
# SPEC v0.74.1: Presentation handbook

**Issue:** [#139](https://github.com/murilobellatini/oncall-agent/issues/139) | **Version:** 0.74.1 | **PRD:** [PRD-v0.74.1](PRD-v0.74.1.md)

One docs page and one link. Effort: minutes.

## Test strategy

One unit test file, `tests/unit/test_handbook.py`, reading the markdown only.

## Acceptance criteria

### HB1 Handbook
- **AC-HB1.1** Given `docs/handbook.md`, when read, then its first two sections are the benchmark and the new scenario with a golden. *Test: `unit/test_handbook`*
- **AC-HB1.2** Given `docs/handbook.md`, when read, then every relative link points to a file that exists. *Test: `unit/test_handbook`*
- **AC-HB1.3** Given `docs/run-it-yourself.md`, when read, then it links to `handbook.md`. *Test: `unit/test_handbook`*

## Tasks

- [x] Test first
- [x] Handbook, links, `VERSION`, `CHANGELOG.md`
