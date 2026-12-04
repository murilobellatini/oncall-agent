---
type: PRD
title: PRD v0.49.0 Verbose hooks
release: v0.49.0
version: 0.49.0
issue: 91
spec: SPEC-v0.49.0.md
status: draft
backfilled: false
---
# PRD v0.49.0: Verbose hooks

**Issue:** [#91](https://github.com/murilobellatini/oncall-agent/issues/91) | **Version:** 0.49.0 | **SPEC:** [SPEC-v0.49.0](SPEC-v0.49.0.md)

**Problem:** `install-hooks.sh` and the git hooks print little or raw tool output, unlike the other scripts (see [PRD-v0.44.0](PRD-v0.44.0.md)).
**Goal:** 5 of 5 entry points print one line per step with ok, warn or failed and a summary; 0 change in what they do or their exit codes.

## Scope

- `install-hooks.sh`, `pre-commit`, `commit-msg`, `pre-push`, `post-merge` source `scripts/lib/ui.sh`
- Waiting on the LLM is visible: calling line, live counter on a terminal, retry and fallback lines, tool durations; request timeout 20 s (`GEMINI_TIMEOUT`); working models first in the fallback chain
- Every printed line starts with the time (`HH:MM:SS`): scripts, hooks, model calls and the run's step lines; shared helpers `ui.sh` and `incident_agent/clock.py`; stored steps unchanged
- The run start line says where the model and timeout come from (shell, `.env`, default) and warns when the shell overrides `.env`
- The run log colours each step by type and outcome with the report palette, with a one-line legend first; plain without a terminal or with `NO_COLOR`
- The [run guide](../../docs/run-it-yourself.md) shows a sample, `NO_COLOR` and `install-hooks.sh`

**Out of scope:** what the hooks check, CI, Python scripts.

## Mock

```text
$ git push
== pre-push
  ok      branch name feat/x
  ok      lint, docstrings, nesting, old names
  ok      types (mypy)
  ok      tests
  ok      releases consistent
  warn    no pull request for this branch, PR gates skipped
6 steps: 5 ok, 1 warn, 0 failed
```

## Tasks

- [ ] Tests first in `tests/unit/test_hooks_verbose.py`
- [ ] Hooks, run guide, `VERSION` 0.49.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-UI4.1 to AC-UI4.4 in [SPEC-v0.49.0](SPEC-v0.49.0.md).

## Acceptance

Commit and push in a terminal look professional (owner).

## Evidence

Filled at release: tests and CI run.
