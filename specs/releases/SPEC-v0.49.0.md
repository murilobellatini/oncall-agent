---
type: Spec
title: SPEC v0.49.0 Verbose hooks
release: v0.49.0
version: 0.49.0
issue: 91
prd: PRD-v0.49.0.md
status: draft
---
# SPEC v0.49.0: Verbose hooks

**Issue:** [#91](https://github.com/murilobellatini/oncall-agent/issues/91) | **Version:** 0.49.0 | **PRD:** [PRD-v0.49.0](PRD-v0.49.0.md)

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

### UI5 Waiting on the model is visible
- **AC-UI5.1** Given a model call, when it runs, then `calling <model> ...` is printed, and on a terminal a live `waiting 12s` counter that is cleared after; off a terminal there is no counter. *Test: `unit/test_gemini`*
- **AC-UI5.2** Given a 503 or a model that hangs, when the client retries or falls back, then one line says `Gemini busy (503), retry 2 of 3` or `no answer in 20s, trying <next model>`; a hanging model is not retried. *Test: `unit/test_gemini`*
- **AC-UI5.3** Given no setting, when a request is sent, then its timeout is 20 s; `GEMINI_TIMEOUT` or `timeout=` changes it. *Test: `unit/test_gemini`*
- **AC-UI5.4** Given `FALLBACK_MODELS`, when read, then `gemini-3.5-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite` come first and `gemini-flash-latest` last. *Test: `unit/test_gemini`*
- **AC-UI5.5** Given a tool call in `run.py`, when it ends, then a line gives its name and duration. *Test: `unit/test_run_progress`*

### UI6 Every line has a time
- **AC-UI6.1** Given `scripts/lib/ui.sh` (scripts, hooks) and the model client, when a line is printed, then it starts with `HH:MM:SS` local time, and times never go backwards. *Test: `unit/test_shell_ui`, `unit/test_hooks_verbose`, `unit/test_gemini`*
- **AC-UI6.2** Given a run, when the agent prints a step line (reasoning, action, observation, guard) or a tool line, then it starts with `HH:MM:SS`, never backwards. The format comes from one helper, `incident_agent/clock.py` (new: none existed on main or in PR #95). *Test: `unit/test_run_progress`*
- **AC-UI6.3** Given the stored step data, when the run ends, then the steps carry no time: it is added only when printing. The `at` field belongs to #76. *Test: `unit/test_run_progress`*

### UI7 Settings say where they come from
- **AC-UI7.1** Given a model set only in `.env`, when a run starts, then the line reads `model <name> (from .env)`, with no warning. *Test: `unit/test_run_progress`*
- **AC-UI7.2** Given a model set in the shell and in `.env`, when a run starts, then the line reads `model <name> (from shell, overrides .env)`, a `warn` line names `.env`, and the shell value still wins. *Test: `unit/test_run_progress`*

### UI8 Coloured run log
- **AC-UI8.1** Given a step line in the run log, when printed in colour, then its colour comes from `report/palette.py`: reasoning blue, action violet, observation grey, guard decision amber, a healthy check green, a failure or denied action red, a harness-forced (unverified) step dim. *Test: `unit/test_term_colours`*
- **AC-UI8.2** Given output that is not a terminal or `NO_COLOR` set, when printed, then there are no escape codes; the one-line legend at the start is plain too. *Test: `unit/test_term_colours`*
- **AC-UI8.3** Given a run with colour forced, when it prints, then each line is the time, then the coloured step, and `run.py` prints the legend first. *Test: `unit/test_term_colours`*

Tests use a fake slow model and a fake 503 model (mocked `requests.post`), no network. The request code path is otherwise unchanged.

## Tasks

- [ ] Tests first
- [ ] Hooks and `install-hooks.sh` use `scripts/lib/ui.sh`, same checks and exit codes
- [ ] `gemini.py` and `run.py`: calling, waiting, retry and fallback lines, 20 s timeout, new model order, tool durations
- [ ] Run guide: sample output, `NO_COLOR`, `install-hooks.sh`
- [ ] `VERSION` 0.49.0, `CHANGELOG.md`, ACs name their tests
