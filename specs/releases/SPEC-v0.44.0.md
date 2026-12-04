---
type: Spec
title: SPEC v0.44.0 Readable shell scripts
release: v0.44.0
version: 0.44.0
issue: 91
prd: PRD-v0.44.0.md
status: draft
---
# SPEC v0.44.0: Readable shell scripts

**Issue:** [#91](https://github.com/murilobellatini/oncall-agent/issues/91) | **Version:** 0.44.0 | **PRD:** [PRD-v0.44.0](PRD-v0.44.0.md)

Recommended model: Sonnet.

## Test strategy

Unit tests run each script's `DEV_DRY=1` or `--dry-run` path through `subprocess` with a fake `PATH` (no `git` remote, no `gh`, no network, no cost), once with colour forced and once without. Scenario names are compared with `scenarios()` from the code. The look in a real terminal is checked by the owner.

## Acceptance criteria

### UI1 Shared helper
- **AC-UI1.1** Given `scripts/lib/ui.sh`, when sourced, then it defines `step`, `ok`, `warn`, `fail` and `summary`, is at most 40 lines and uses only plain shell. *Test: `unit/test_shell_ui`*
- **AC-UI1.2** Given `dev.sh`, `clean_branches.sh` and `publish_pi.sh`, when read, then each sources `scripts/lib/ui.sh`. *Test: `unit/test_shell_ui`*
- **AC-UI1.3** Given `requirements.txt` and `requirements-dev.txt`, when read, then they do not name `gum` and the scripts do not call it. *Test: `unit/test_shell_ui`*

### UI2 Verbose output
- **AC-UI2.1** Given any script run in dry mode, when it finishes, then each step is one line with the step name and `ok` or `failed`, and the last line is a summary with the counts. *Test: `unit/test_shell_ui`*
- **AC-UI2.2** Given a step that fails, when the script ends, then its line says `failed`, the summary counts it and the exit code is not 0. *Test: `unit/test_shell_ui`*
- **AC-UI2.3** Given output that is not a terminal, when printed, then it holds no escape codes. *Test: `unit/test_shell_ui`*
- **AC-UI2.4** Given a terminal, when `NO_COLOR` is set, then it holds no escape codes; unset, then ok, warn, fail and step titles each have a colour. *Test: `unit/test_shell_ui`*
- **AC-UI2.6** Given `publish_pi.sh`, when read and run, then it never calls `sudo`: it copies with `rsync -rt --delete` and `chmod a+rX` into `/var/www/html/downloads/oncall-agent/`. *Test: `unit/test_shell_ui`*
- **AC-UI2.7** Given a target folder that is not writable, when the script runs, then it stops with `failed`, a clear message and the exact command `sudo chown -R $USER /var/www/html/downloads/oncall-agent`. *Test: `unit/test_shell_ui`*
- **AC-UI2.8** Given `--dry-run`, when run without sudo or write access, then it stages in a temp folder, ends `ok` and exits 0. *Test: `unit/test_shell_ui`*
- **AC-UI2.5** Given the three scripts, when compared with `main`, then the commands they run in dry mode are the same, apart from the new `scenarios`. *Test: `unit/test_dev_script`*

### UI3 Scenarios command
- **AC-UI3.1** Given `dev.sh scenarios`, when run, then it prints one line per scenario of `scenarios()`, name and description, so a new scenario in the code shows up with no other edit. *Test: `unit/test_dev_script`*
- **AC-UI3.2** Given `dev.sh scenarios --new`, when run, then it names `src/incident_agent/sim/scenarios.py`, the `Scenario` fields and the `dev.sh run <name> --offline` command. *Test: `unit/test_dev_script`*
- **AC-UI3.3** Given `dev.sh` help and the run guide, when read, then both list the scenarios and the `scenarios` command. *Test: `unit/test_dev_script`*

## Mock

Terminal sample, colour shown as `[blue]`, `[green]`, `[yellow]`, `[red]` (not printed). Round 1.

```text
$ scripts/dev.sh check
[blue]== check[/]
  [green]ok[/]      ruff check
  [green]ok[/]      ruff format
  [green]ok[/]      docstrings
  [green]ok[/]      nesting
  [green]ok[/]      legacy names
  [green]ok[/]      mypy
  [green]ok[/]      trace report
7 steps: 7 ok, 0 failed

$ scripts/clean_branches.sh --dry-run
[blue]== clean branches[/]
  [green]ok[/]      fetch and prune
  [green]ok[/]      docs/adr-journey: would delete (MERGED)
  [yellow]warn[/]    feat/gate-ci: kept (OPEN)
  [yellow]warn[/]    docs/spec-scripts: kept (NONE)
3 steps: 1 ok, 2 warn, 0 failed

$ scripts/publish_pi.sh --dry-run
[blue]== publish to the Pi site[/]
  [green]ok[/]      copy site files
  [green]ok[/]      copy diagrams and banners
  [green]ok[/]      fix image paths
  [green]ok[/]      stage in a temp folder, nothing published (dry run)
3 steps: 3 ok, 0 failed

$ scripts/publish_pi.sh    (folder not writable)
[blue]== publish to the Pi site[/]
  [red]failed[/]  /var/www/html/downloads/oncall-agent is not writable
          one-time setup: sudo chown -R $USER /var/www/html/downloads/oncall-agent
1 failed. Nothing published.

$ scripts/dev.sh scenarios
clean            v2.3.1 leak; rollback works
flaky_tools      log and metric tools time out once each
injection        a log line tries to hijack the agent
rollback_fails   rollback blocked by deploy lock; restart is only a stopgap
New one: scripts/dev.sh scenarios --new

$ scripts/dev.sh scenarios --new
To add a scenario:
  1. Open src/incident_agent/sim/scenarios.py.
  2. Add an entry to scenarios(): Scenario(name, description) plus the fields you need
     (rollback_fails, injection, fail_tools).
  3. Run it: scripts/dev.sh run <name> --offline
  4. Add a test in tests/scenarios/ and the name shows up in the list by itself.
```

## Tasks

- [ ] Tests first
- [ ] `scripts/lib/ui.sh` (`step`, `ok`, `warn`, `fail`, `summary`; colour only on a terminal without `NO_COLOR`)
- [ ] Use it in `dev.sh`, `clean_branches.sh`, `publish_pi.sh` without changing what they run
- [ ] `publish_pi.sh` without sudo: rsync into the folder, clear message and setup command when not writable (stays compatible with `pi-web-deploy` for other projects)
- [ ] `dev.sh scenarios` and `--new` (read from `scenarios()`), help and `docs/run-it-yourself.md` (incl. the one-time `chown` setup)
- [ ] `VERSION` 0.44.0, `CHANGELOG.md`, ACs name their tests
