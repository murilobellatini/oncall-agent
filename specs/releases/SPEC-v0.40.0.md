---
type: Spec
title: SPEC v0.40.0 README links the changelog
release: v0.40.0
version: 0.40.0
issue: 2
prd: PRD-v0.40.0.md
status: in review
---
# SPEC v0.40.0: README links the changelog

**Issue:** [#2](https://github.com/murilobellatini/oncall-agent/issues/2) | **Version:** 0.40.0 | **PRD:** [PRD-v0.40.0](PRD-v0.40.0.md)

Recommended model: Sonnet. Extends [SPEC-v0.36.0](SPEC-v0.36.0.md).

## Test strategy

One unit test on plain files, no network, no cost: `tests/unit/test_repo_layout.py`.

## Acceptance criteria

### RN1 One place for what's new
- **AC-RN1.1** Given `README.md`, when read, then it links `CHANGELOG.md` and holds no release table. *Test: `unit/test_repo_layout`*

## Tasks

- [x] Test first
- [x] README, `VERSION` 0.40.0, `CHANGELOG.md`, AC names its test
