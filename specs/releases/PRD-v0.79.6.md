---
type: PRD
title: PRD v0.79.6 Readable help for every script
release: v0.79.6
version: 0.79.6
issue: 161
spec: SPEC-v0.79.6.md
status: in-progress
---
# PRD v0.79.6: Readable help for every script

**Issue:** [#161](https://github.com/murilobellatini/oncall-agent/issues/161) | **Version:** 0.79.6 | **SPEC:** [SPEC-v0.79.6](SPEC-v0.79.6.md)

**Problem:** scripts answer `--help` in different ways, and some run work instead (`merge_queue.py` ran the whole queue).
**Goal:** every entry point answers `--help` with exit 0 and a Usage line, and runs nothing.

## Scope

- Land the owner's branch `feat/readable-cli-help` (clear help for `run.py` and `scripts/dev.sh`)
- Every script in `scripts/*/*.py`, `scripts/*/*.sh` and the git hooks answers `--help` first, before any work
- One shared test; the run guide and the handbook say so

**Out of scope:** changing what any script does without `--help`.

## Tasks

- [x] Tests first: `tests/unit/test_cli_help.py`
- [x] Help guard in every script; docs updated

## Spec

Criteria in [SPEC-v0.79.6](SPEC-v0.79.6.md).

## Acceptance

See the SPEC: each criterion names its test; the owner checks the item in the issue (owner).

## Evidence

Unit tests, run in the pre-push hook.
