---
type: Spec
title: SPEC v0.79.6 Readable help for every script
release: v0.79.6
version: 0.79.6
issue: 161
prd: PRD-v0.79.6.md
status: in-progress
---
# SPEC v0.79.6: Readable help for every script

**Issue:** [#161](https://github.com/murilobellatini/oncall-agent/issues/161) | **Version:** 0.79.6 | **PRD:** [PRD-v0.79.6](PRD-v0.79.6.md)

Recommended model: Sonnet.

## Test strategy

Offline unit tests, no network, no cost.

## Acceptance criteria

### HP1 Help for every script
- **AC-HP1.1** Given `run.py`, every script folder, `dev.sh` and the hooks, then the test lists them all as entry points. *Test: `unit/test_cli_help`*
- **AC-HP1.2** Given any entry point, when run with `--help`, then it exits 0 and prints a Usage line. *Test: `unit/test_cli_help`*
- **AC-HP1.3** Given `--help` on every script, then no file under docs, specs, scripts, src, tests or runs changes. *Test: `unit/test_cli_help`*
- **AC-HP1.4** Given `merge_queue.py --help`, then it prints its usage and never starts the queue. *Test: `unit/test_cli_help`*
- **AC-HP1.5** Given the run guide and the handbook, then both say every script answers `--help` and runs nothing. *Test: `unit/test_cli_help`*

## Tasks

- [x] Tests first
- [x] Code and docs
- [x] `VERSION`, `CHANGELOG.md`, ACs name their tests

## Evidence

`tests/unit`, run by the pre-push hook.
