---
type: Spec
title: SPEC v0.41.0 Close gate in CI and a sparing runner
release: v0.41.0
version: 0.41.0
issue: 65
prd: PRD-v0.41.0.md
status: in review
---
# SPEC v0.41.0: Close gate in CI and a sparing runner

**Issue:** [#65](https://github.com/murilobellatini/oncall-agent/issues/65) | **Version:** 0.41.0 | **PRD:** [PRD-v0.41.0](PRD-v0.41.0.md)

Recommended model: Sonnet. Extends [SPEC-v0.27.0](SPEC-v0.27.0.md) and [SPEC-v0.23.0](SPEC-v0.23.0.md).

## Test strategy

Unit tests with plain data, no network, no cost: `tests/unit/test_gate_ci.py`. Workflow files are read as text.

## Acceptance criteria

### X1 Close gate in CI
- **AC-X1.1** Given a PR body, when the gate runs with `--text`, then only the cards of the issues it closes are checked. *Test: `unit/test_gate_ci`*
- **AC-X1.2** Given a pull request, when it opens or changes, then `close-gate.yml` runs the gate with the board token, and skips with a notice when the token is missing. *Test: `unit/test_gate_ci`*

### X2 Idle means a quick end
- **AC-X2.1** Given only drafts and `needs-fix` PRs and nothing pending, when prechecked, then the verdict is idle. *Test: `unit/test_gate_ci`*
- **AC-X2.2** Given an open ready PR, when prechecked, then there is work. *Test: `unit/test_gate_ci`*
- **AC-X2.3** Given a recent merge or a Done card with an open issue, when the sync is prechecked, then there is work; the queue has none. *Test: `unit/test_gate_ci`*
- **AC-X2.4** Given the precheck cannot read GitHub, when run, then the job runs anyway. *Test: `unit/test_gate_ci`*

### X3 Wired in
- **AC-X3.1** Given `merge-queue.yml`, when read, then the precheck comes first, the queue and the sync steps depend on it, and the timer is hourly. *Test: `unit/test_gate_ci`*
- **AC-X3.2** Given `ci.yml`, when read, then superseded runs are cancelled and tests, lint, types, scans and e2e skip description edits. *Test: `unit/test_gate_ci`*

## Decision: the timer

The queue starts when CI completes, so the 15-minute timer was only a backstop (a stuck PR, an owner moving a card to Done). Hourly keeps that backstop at a quarter of the runs; a manual run is always possible.

## Mock

```
$ python scripts/precheck.py queue
idle: no ready PR
```

## Tasks

- [x] Tests first: `tests/unit/test_gate_ci.py`
- [x] `close-gate.yml`, `precheck.py`, `--text` on the gate, merge-queue and CI changes
- [x] `scripts/README.md`, ways diagram (Close gate), traceability
- [x] Bump `VERSION` to 0.41.0, `CHANGELOG.md`, ACs name their tests
