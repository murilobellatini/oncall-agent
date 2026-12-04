---
type: Spec
title: SPEC v0.47.0 Verbose hooks
release: v0.47.0
version: 0.47.0
issue: 91
prd: PRD-v0.47.0.md
status: draft
---
# SPEC v0.47.0: Verbose hooks

**Issue:** [#91](https://github.com/murilobellatini/oncall-agent/issues/91) | **Version:** 0.47.0 | **PRD:** [PRD-v0.47.0](PRD-v0.47.0.md)

Recommended model: Sonnet.

## Test strategy

Each hook runs in a temp git repo with stub tools (`ruff`, `gitleaks`, `gh`, `dev.sh`), no network, no cost. Tests assert the step lines and that exit codes are the same as before. Hooks stay fast: they add no command.

## Acceptance criteria

### UI4 Verbose hooks
- **AC-UI4.1** Given `install-hooks.sh` and each hook, when read, then each sources `scripts/lib/ui.sh`. *Test: `unit/test_hooks_verbose`*
- **AC-UI4.2** Given a passing run, when a hook ends, then it printed one `ok` or `warn` line per check and a summary line, with exit code 0 (`install-hooks.sh` sets `core.hooksPath`). *Test: `unit/test_hooks_verbose`*
- **AC-UI4.3** Given a failing check (ruff, gitleaks, subject, branch, main push, lint, tests), when a hook runs, then its line says `failed`, the summary counts it and the exit code is not 0, as before. *Test: `unit/test_hooks_verbose`*
- **AC-UI4.4** Given hook output, when piped or with `NO_COLOR`, then it has no escape codes; with `FORCE_COLOR` it has colours. *Test: `unit/test_hooks_verbose`*
- **AC-UI4.5** Given the run guide, when read, then it mentions `install-hooks.sh`, `NO_COLOR`, one line per step, `scenarios` and the sudo-free publish `chown` setup. *Test: `unit/test_hooks_verbose`*

## Tasks

- [ ] Tests first
- [ ] Hooks and `install-hooks.sh` use `scripts/lib/ui.sh`, same checks and exit codes
- [ ] Run guide: sample output, `NO_COLOR`, `install-hooks.sh`
- [ ] `VERSION` 0.47.0, `CHANGELOG.md`, ACs name their tests
