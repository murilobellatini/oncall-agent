---
type: Spec
title: SPEC v0.49.0 Owner checks carry links
release: v0.49.0
version: 0.49.0
issue: 30
prd: PRD-v0.49.0.md
status: draft
---
# SPEC v0.49.0: Owner checks carry links

**Issue:** [#30](https://github.com/murilobellatini/oncall-agent/issues/30) | **Version:** 0.49.0 | **PRD:** [PRD-v0.49.0](PRD-v0.49.0.md)

Recommended model: Sonnet (text rules, one test).

## Test strategy

Unit tests on plain files, no network, no cost: `tests/unit/test_owner_links.py`. Edge cases: an owner item without a link is stuck; a link then `(owner)` passes.

## Acceptance criteria

### OL1 Owner items carry links
- **AC-OL1.1** Given the skills `write-short`, `issue` and `close`, when read, then each says an owner item is a clickable link then `(owner)`. *Test: `unit/test_owner_links`*
- **AC-OL1.2** Given the issue and PR templates, when read, then they say the same. *Test: `unit/test_owner_links`*
- **AC-OL1.3** Given an open item ending `(owner)`, when it has no link, then it is stuck; with a link it is not. *Test: `unit/test_owner_links`*

## Tasks

- [x] Tests first
- [x] Skills, templates and Acceptance cards
- [x] `VERSION` 0.49.0, `CHANGELOG.md`, ACs name their tests
