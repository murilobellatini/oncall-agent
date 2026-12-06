---
type: Spec
title: SPEC v0.79.7 Tag versions a squash merge skipped
release: v0.79.7
version: 0.79.7
issue: 168
prd: PRD-v0.79.7.md
status: in-progress
---
# SPEC v0.79.7: Tag versions a squash merge skipped

**Issue:** [#168](https://github.com/murilobellatini/oncall-agent/issues/168) | **Version:** 0.79.7 | **PRD:** [PRD-v0.79.7](PRD-v0.79.7.md)

Recommended model: Sonnet.

## Test strategy

One offline unit test with a fake history. No network, no cost.

## Acceptance criteria

### TG1 Skipped versions
- **AC-TG1.1** Given a history where VERSION jumps from 0.79.0 to 0.79.3, when a skipped version is looked up, then it takes the first commit with a higher VERSION, and a version above all commits still fails. *Test: `unit/test_release_tag`*

## Tasks

- [x] Tests first
- [x] Fix, `VERSION` 0.79.7, `CHANGELOG.md`

## Evidence

`tests/unit/test_release_tag.py`.
