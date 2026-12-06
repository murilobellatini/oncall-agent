---
type: Spec
title: SPEC v0.79.9 Release check accepts skipped versions
release: v0.79.9
version: 0.79.9
issue: 168
prd: PRD-v0.79.9.md
status: in-progress
---
# SPEC v0.79.9: Release check accepts skipped versions

**Issue:** [#168](https://github.com/murilobellatini/oncall-agent/issues/168) | **Version:** 0.79.9 | **PRD:** [PRD-v0.79.9](PRD-v0.79.9.md)

Recommended model: Sonnet.

## Test strategy

The test runs the check line of the workflow in bash with fake values. No network, no cost.

## Acceptance criteria

### SK1 Skipped versions
- **AC-SK1.1** Given a tag and the VERSION at its commit, when step 4 of `release.yml` runs, then it passes when VERSION is equal or higher and fails when it is lower. *Test: `unit/test_release_workflows`*

## Tasks

- [x] Tests first
- [x] Workflow, `VERSION` 0.79.9, `CHANGELOG.md`

## Evidence

`tests/unit/test_release_workflows.py`.
