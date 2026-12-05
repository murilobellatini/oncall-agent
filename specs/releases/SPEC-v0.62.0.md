---
type: Spec
title: SPEC v0.62.0 Remove what is not core
release: v0.62.0
version: 0.62.0
issue: 109
prd: PRD-v0.62.0.md
status: draft
---
# SPEC v0.62.0: Remove what is not core

**Issue:** [#109](https://github.com/murilobellatini/oncall-agent/issues/109) | **Version:** 0.62.0 | **PRD:** [PRD-v0.62.0](PRD-v0.62.0.md)

Recommended model: Sonnet (folds touch imports and tests; Haiku is too loose here).

Nothing is deleted or moved in this draft. The build starts when the owner moves the card to In Development. It lands last in the release, after #111, #110, #115, #108 and #107, as the final tidy-up. Bare minimum: fewer files in `scripts/`, `journey/` and `report/`, with every must-show feature kept.

## Test strategy

One new file, `tests/unit/test_repo_clean.py`: plain file checks, no network. Existing tests keep their names and assertions and only change the import or path they point at (`test_check_go_gate`, `test_check_open_items`, `test_close_gate`, `test_check_releases`, `test_release_tag`, `test_check_docstrings`, `test_check_nesting`, `test_check_legacy_names`, `test_journey_*`, `test_repo_layout`, `test_dev_script`). Run with `scripts/dev.sh test` and `scripts/dev.sh check`.

## Acceptance criteria

- **AC-RC1** Given the repo after the build, when listed, then the deleted paths are gone: `specs/mocks/`, `specs/planned/` (its text lives in issue #1), `tests/fixtures/spec_before_split.md`, and the 9 deleted scripts in the table; no live Markdown, workflow, hook or skill names them. *Test: `unit/test_repo_clean`*
- **AC-RC2** Given `scripts/`, when listed, then the top holds only `dev.sh` and `README.md` (plus the deck files [#110](https://github.com/murilobellatini/oncall-agent/issues/110) keeps), the rest sits in `lib/`, `hooks/`, `checks/`, `board/`, `ci/`, `generators/`, and every script has a caller (CI, hook, `dev.sh`, skill or test). *Test: `unit/test_repo_clean`, `unit/test_repo_layout`*
- **AC-RC3** Given `src/incident_agent/journey/` and `report/`, when listed, then `journey/` has 9 modules (was 13) and `report/` keeps `schema.py` and `render.py` after [#107](https://github.com/murilobellatini/oncall-agent/issues/107); no import points at a folded module. *Test: `unit/test_repo_clean`, `unit/test_journey_cli`*
- **AC-RC4** Given the folded checks, when run, then each rule behaves as before: docstrings, nesting and legacy names in `checks/check_code.py`; go, close and open-items gates in `checks/gates.py`; release checks, tags and notes in `ci/releases.py`. *Test: the existing test files above*
- **AC-RC5** Final validation, all true before the card is done: the deck runs fully; `scripts/dev.sh journey` renders a page for every case at `journey/<case>/report.html`; the CLI runs a new scenario ([#108](https://github.com/murilobellatini/oncall-agent/issues/108)); the benchmark ([#115](https://github.com/murilobellatini/oncall-agent/issues/115)) runs; `scripts/dev.sh test` and `scripts/dev.sh check` are green. *Test: the commands, run by hand and in CI*

## Audit: every script, with its caller

Drastic rule: a file stays only if CI, a hook, `dev.sh`, a skill, a test or the deck calls it. Files that [#107](https://github.com/murilobellatini/oncall-agent/issues/107) (old report views) or [#110](https://github.com/murilobellatini/oncall-agent/issues/110) (deck, slides, playground, landing) delete are not listed here.

### scripts/ (40 entries now, 24 after)

| Path | Action | Caller that justifies it |
|---|---|---|
| `backfill_steps.py` | delete | none, one-time backfill |
| `regen_samples.py` | delete | none; [#111](https://github.com/murilobellatini/oncall-agent/issues/111) owns the real-run command |
| `bundle_docs.py` (+ `test_bundle_docs`, `dev.sh bundle`) | delete | only its own test and a `dev.sh` verb; NotebookLM helper |
| `ci_cost.py` (+ `test_ci_cost` cost parts) | delete | only its test; the workflow-shape checks of `test_ci_cost` move to `test_repo_layout` |
| `ci_explain.py` | delete | summary step in `ci.yml` and `nightly-run.yml` is dropped; the job log says the same |
| `precheck.py` | delete | none (README only) |
| `show_report.py` | delete | `dev.sh report` only; journey `report.html` replaces it ([#107](https://github.com/murilobellatini/oncall-agent/issues/107)) |
| `journey.py` | fold into `dev.sh` | 10-line wrapper; `dev.sh journey` calls `python -m incident_agent.journey.cli` |
| `make_banners.py` | fold into `generators/make_diagrams.py` | visual-docs skill, AGENTS rule; one generator, `--banners` flag, `banners.json` beside it |
| `check_docstrings.py`, `check_nesting.py`, `check_legacy_names.py` | fold into `checks/check_code.py` | `dev.sh check` |
| `check_go_gate.py`, `check_close_gate.py`, `check_open_items.py` | fold into `checks/gates.py` (`go`, `close`, `open`) | pre-push hook, `ci.yml`, `open-items.yml` |
| `board_names.py`, `close_gate.py` | fold into `board/sync_board.py` | `sync_board` library, `gates.py` imports it |
| `check_releases.py`, `release_tag.py`, `release_notes.py` | fold into `ci/releases.py` | pre-push hook, `ci.yml`, `release.yml`, deliver skill |
| `check_commit_msg.py` | keep in `checks/` | commit-msg hook, `ci.yml` |
| `check_links.py` | keep in `checks/` | `ci.yml`, issue, close and write-short skills |
| `check_spec_pair.py` | keep in `checks/` | pre-push hook, `ci.yml`, spec skill |
| `trace_report.py` | keep in `checks/` | `dev.sh check`, deliver skill |
| `check_run.py` | keep in `checks/` | `nightly-run.yml` |
| `merge_queue.py` | keep in `board/` | `merge-queue.yml`, board and close skills |
| `sync_board.py` | keep in `board/` | post-merge hook, `merge-queue.yml`, board skill |
| `set_models.py` | keep in `board/` | issue, board and pick-model skills |
| `clean_branches.sh` | keep in `board/` | post-merge hook |
| `make_diagrams.py`, `banners.json` | keep in `generators/` | visual-docs skill, AGENTS rule, `test_ways_diagram` |
| `publish_pi.sh` | keep in `ci/` | `dev.sh journey --publish` |
| `install-hooks.sh`, `hooks/*` (4) | keep in `hooks/` | git, setup, hooks skill |
| `lib/ui.sh`, `dev.sh`, `README.md` | keep | every script, every command |
| `make_deck.py`, `check_slides.py`, `make_playground.py` | not ours | [#110](https://github.com/murilobellatini/oncall-agent/issues/110) decides and places them |

Result: 9 files deleted, 12 folded into 5, the rest grouped in 6 folders. `checks/` 7 files, `board/` 4, `ci/` 2, `generators/` 2, `hooks/` 5, `lib/` 1, top 2.

### journey/ (13 modules now, 9 after)

| Module | Action | Why |
|---|---|---|
| `markdown.py`, `cases.py` | fold into `build.py` | 30 and 60 lines, only `build` and `cli` use them |
| `panels.py` | fold into `page.py` | only `page` imports it |
| `fakes.py` | fold into `shared.py` | small constants and fakes; `shared` is the base module, so no cycle |
| `build.py`, `page.py`, `chat.py`, `issue.py`, `mail.py`, `facts.py`, `shared.py`, `checks.py`, `cli.py` | keep | `dev.sh journey`, `checks.py` guards every case in CI, `assets/` is the pages' CSS and JS |

The four pages (chat, issue, email, report) stay four pages; no behaviour changes, same `journey/<case>/report.html`.

### report/ (14 modules now)

[#107](https://github.com/murilobellatini/oncall-agent/issues/107) deletes the 8 old views (`web`, `markdown`, `view`, `glance`, `css`, `icons`, `export`, `page`). Here, after it: `term.py` folds into `render.py`; `limits.py`, `steps.py` and `palette.py` fold into `schema.py` (journey and checks import them). Keeps `schema.py` and `render.py`, the report contract and its text view.

## Tasks

- [ ] Tests first: `tests/unit/test_repo_clean.py` with the checks above
- [ ] Delete the 9 scripts, `specs/mocks/`, `specs/planned/` (text to issue #1) and the fixture; trim `test_spec_migration.py`, `test_ci_cost.py`
- [ ] Fold the scripts and move the survivors into the folders; fix `ROOT`, `sys.path`, `.github`, hooks, `dev.sh`, skills, docs and tests
- [ ] Fold the journey and report modules; fix imports
- [ ] Rewrite `scripts/README.md` as the folder index; regenerate `docs/traceability.md`
- [ ] Final validation (AC-RC5), then `VERSION` 0.62.0, `CHANGELOG.md`, ACs name their tests

## Risks

- About 100 files name `scripts/` paths. Mitigation: `test_repo_layout` and a grep before the push.
- Folded modules break imports and `ROOT` paths. Each fold gets its old test file run unchanged.
- Installed hooks point at old paths: re-run `scripts/hooks/install-hooks.sh` after the merge.
- Lands last: it must follow #111, #110, #115, #108 and #107, so it never deletes a file they use. If one of them is not merged, its files are left out of the build.
- Historical criteria name `test_spec_migration`; the file stays (trimmed).

## Effort

Spec: this draft. Build: about 1 day.
