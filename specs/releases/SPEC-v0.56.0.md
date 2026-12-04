---
type: Spec
title: SPEC v0.56.0 Create your own case
release: v0.56.0
version: 0.56.0
issue: 76
prd: PRD-v0.56.0.md
status: draft
---
# SPEC v0.56.0: Create your own case

**Issue:** [#76](https://github.com/murilobellatini/oncall-agent/issues/76) | **Version:** 0.56.0 | **PRD:** [PRD-v0.56.0](PRD-v0.56.0.md)

Recommended model: Sonnet (docs and one test).

## Test strategy

Unit tests on plain files and the scripted model, no network, no cost: `tests/unit/test_dev_guide.py`.

## Acceptance criteria

### CC Create your own case
- **AC-CC1** Given the guide, when read, then a section "Create your own case" has the steps define, list, run scripted, run live, journey, publish, and names `build/journey/` and what CI checks; every `scripts/dev.sh` command in it exists. *Test: `unit/test_dev_guide`*
- **AC-CC2** Given a new scenario with no script of its own, when run offline, then it gets the closest script and finishes. *Test: `unit/test_dev_guide`*

## Tasks

- [x] Tests first
- [x] Guide section and `run.py` fix
- [x] `VERSION` 0.56.0, `CHANGELOG.md`, ACs name their tests
