---
type: PRD
title: PRD v0.44.0 Readable shell scripts
release: v0.44.0
version: 0.44.0
issue: 91
spec: SPEC-v0.44.0.md
status: draft
backfilled: false
---
# PRD v0.44.0: Readable shell scripts

**Issue:** [#91](https://github.com/murilobellatini/oncall-agent/issues/91) | **Version:** 0.44.0 | **SPEC:** [SPEC-v0.44.0](SPEC-v0.44.0.md)

**Problem:** the three scripts in the [run guide](../../docs/run-it-yourself.md) are quiet or print raw tool output, so a reader cannot see each step and its result at a glance.
**Goal:** every step prints one line (what, then ok or failed) plus a summary: 3 of 3 scripts, same look, 0 new dependencies.

## Scope

- Shared helper `scripts/lib/ui.sh` (about 30 lines, plain shell, standard colour codes) with `step`, `ok`, `warn`, `fail`, `summary`; sourced by `dev.sh`, `clean_branches.sh`, `publish_pi.sh`
- Verbose by default, colours off when output is not a terminal or `NO_COLOR` is set
- `dev.sh scenarios` lists the scenarios from the code, `dev.sh scenarios --new` explains how to add one; both in the `dev.sh` help and the run guide
- `publish_pi.sh` works always without sudo: one-time `sudo chown -R $USER /var/www/html/downloads/oncall-agent` (in the run guide), then it copies straight in; not writable means a clear stop with that command; `--dry-run` never needs sudo. Compatible with `pi-web-deploy` for other projects.
- Decision: no `gum`, no change to `requirements.txt`

**Out of scope:** what the scripts do (no behaviour change besides `scenarios` and no sudo in `publish_pi.sh`), other scripts, new scenarios.

## Mock

What `scripts/dev.sh check` and `scripts/dev.sh scenarios` print in a terminal (colour: step titles blue, ok green, warn yellow, failed red). Full mock in the [SPEC](SPEC-v0.44.0.md#mock).

```text
$ scripts/dev.sh check
== check
  ok      ruff check
  ok      ruff format
  ok      docstrings
  ok      nesting
  ok      legacy names
  ok      mypy
  ok      trace report
3 groups, 7 steps: 7 ok, 0 failed

$ scripts/dev.sh scenarios
clean            v2.3.1 leak; rollback works
flaky_tools      log and metric tools time out once each
injection        a log line tries to hijack the agent
rollback_fails   rollback blocked by deploy lock; restart is only a stopgap
New one: scripts/dev.sh scenarios --new
```

## Tasks

- [ ] Tests first (`tests/unit/test_shell_ui.py`, `tests/unit/test_dev_script.py`)
- [ ] `scripts/lib/ui.sh`, then the three scripts use it
- [ ] `dev.sh scenarios` and `--new`, help and run guide
- [ ] `VERSION` 0.44.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-UI1.1 to AC-UI3.3 in [SPEC-v0.44.0](SPEC-v0.44.0.md).

## Acceptance

All criteria pass in the traceability report. The output looks professional in a terminal (owner).

## Evidence

Filled at release: tests and CI run.
