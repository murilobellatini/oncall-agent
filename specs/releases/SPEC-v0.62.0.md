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

Recommended model: Haiku (mechanical moves, strong checks).

Nothing is deleted or moved in this draft. The build starts when the owner moves the card to In Development.

## Test strategy

One new file, `tests/unit/test_repo_clean.py`, with plain file checks and no network: removed paths are gone, every script has a caller, the scripts sit in their folders, and no live file links a removed path. Existing tests guard the moved paths and the index: `unit/test_repo_layout` (paths named in CI, hooks and docs exist), `unit/test_spec_migration` (index cap), `unit/test_dev_script`, `unit/test_trace_report`. Run with `scripts/dev.sh test` and `scripts/dev.sh check`.

## Acceptance criteria

### RC1 Remove what is not core
- **AC-RC1.1** Given the repo after the build, when listed, then `specs/mocks/`, `specs/planned/`, `tests/fixtures/spec_before_split.md`, `scripts/backfill_steps.py` and `scripts/regen_samples.py` do not exist. *Test: `unit/test_repo_clean`*
- **AC-RC1.2** Given the always-on intake, when read, then its text is in issue #1 and `specs/SPEC.md` links that issue instead of a planned file. *Test: `unit/test_repo_clean`*
- **AC-RC1.3** Given the live Markdown, when checked, then no link points at a removed path, and each old mock link names the tag `v0.58.0`. *Test: `unit/test_repo_clean`*

### RC2 Scripts in folders
- **AC-RC2.1** Given `scripts/`, when listed, then only `dev.sh`, `README.md`, `lib/`, `hooks/`, `checks/`, `generators/`, `board/`, `ci/` and the four exempt files (`make_deck.py`, `make_playground.py`, `check_slides.py`, `show_report.py`) are at the top. *Test: `unit/test_repo_clean`*
- **AC-RC2.2** Given each script under `scripts/` except the four exempt files, when searched, then a caller exists in `.github/`, `scripts/hooks/`, `scripts/dev.sh`, `.claude/`, `tests/` or another script. *Test: `unit/test_repo_clean`*
- **AC-RC2.3** Given `check_docstrings` and `check_nesting`, when merged into `scripts/checks/check_code.py`, then `dev.sh check` runs both rules and both old test files pass. *Test: `unit/test_check_docstrings`, `unit/test_check_nesting`*
- **AC-RC2.4** Given CI, hooks, skills and docs, when the moved paths are checked, then every `scripts/` path named there exists. *Test: `unit/test_repo_layout`*

### RC3 Nothing core lost
- **AC-RC3.1** Given `scripts/dev.sh run`, `scenarios` and `journey`, when run, then they work as before. *Test: `unit/test_dev_script`*
- **AC-RC3.2** Given `scripts/trace_report.py`, when run, then no criterion reads `no test found`, because `test_spec_migration` stays (trimmed) for the criteria that name it. *Test: `unit/test_trace_report`*
- **AC-RC3.3** Given the journey report path, when checked, then `journey/<case>/report.html`, the ADRs, specs and skills exist and are unchanged. *Test: `unit/test_repo_clean`*

## Mock

Before, the top of `scripts/` and the tests that point at removed paths:

```
specs/
  mocks/deck-round2/mock1.html                 DELETE
  mocks/visual-report-rollback-fails.html      DELETE
  planned/SPEC-always-on-intake.md             DELETE (text to issue #1)
tests/fixtures/spec_before_split.md            DELETE
tests/unit/test_spec_migration.py              TRIM to index checks
scripts/   (37 scripts, flat)
  backfill_steps.py  regen_samples.py          DELETE
  check_docstrings.py + check_nesting.py       MERGE into checks/check_code.py
```

After:

```
specs/
  SPEC.md                  planned row becomes the issue #1 link, v0.62.0 row added
  releases/                unchanged history (permalinks to v0.58.0 for the mock links)
scripts/
  README.md  dev.sh  lib/ui.sh
  make_deck.py  make_playground.py  check_slides.py  show_report.py   (exempt until #110 and #107)
  checks/      check_close_gate.py  check_code.py  check_commit_msg.py  check_go_gate.py
               check_legacy_names.py  check_links.py  check_open_items.py  check_releases.py
               check_run.py  check_spec_pair.py  trace_report.py
  generators/  banners.json  make_banners.py  make_diagrams.py  bundle_docs.py  journey.py
  board/       board_names.py  close_gate.py  sync_board.py  merge_queue.py  precheck.py
               set_models.py  clean_branches.sh
  ci/          ci_cost.py  ci_explain.py  release_tag.py  release_notes.py  publish_pi.sh
  hooks/       commit-msg  post-merge  pre-commit  pre-push  install-hooks.sh
tests/fixtures/report_schema2.json             unchanged
```

### Delete, merge and keep: each file with its caller

| Path | Action | Reason | Caller |
|---|---|---|---|
| `specs/mocks/` (2 files) | delete | old mocks; a mock lives in the SPEC or `docs/` | none; 4 history links fixed (AC-RC1.3) |
| `specs/planned/SPEC-always-on-intake.md` | delete, text to issue #1 | planned, not scheduled; trace report glob drops it | `specs/SPEC.md` row, `specs/releases/README.md` v0.6.0 row, `scripts/trace_report.py` |
| `tests/fixtures/spec_before_split.md` | delete | fixture of the one-time SPEC split | `test_spec_migration` migration tests only |
| `tests/unit/test_spec_migration.py` | trim, file kept | 3 migration tests go; index cap and no README-only folder stay | `dev.sh check` via trace report; criteria of SPEC-v0.15.0 and SPEC-v0.31.0 name it |
| `scripts/backfill_steps.py` | delete | one-time offline backfill, already run | none |
| `scripts/regen_samples.py` | delete | scripted samples; [#111](https://github.com/murilobellatini/oncall-agent/issues/111) replaces them with real Gemini runs and its own command | none after #111 |
| `scripts/check_docstrings.py` + `check_nesting.py` | merge into `checks/check_code.py` | both walk the same AST paths | `dev.sh check`; their two test files keep their names |
| `checks/check_close_gate.py` | move | close rule as a check | `ci.yml`, board and close skills |
| `checks/check_commit_msg.py` | move | commit message rule | commit-msg hook, `ci.yml` |
| `checks/check_go_gate.py` | move | gates 0 and 1 | pre-push hook, `ci.yml` gate job |
| `checks/check_legacy_names.py` | move | old board names | `dev.sh check` |
| `checks/check_links.py` | move | links before posting | `ci.yml`, issue, close and write-short skills |
| `checks/check_open_items.py` | move | open items have owners | `ci.yml`, `open-items.yml`, pre-push hook |
| `checks/check_releases.py` | move | versions and tags | pre-push hook, `ci.yml` |
| `checks/check_run.py` | move | nightly scenario check | `nightly-run.yml` |
| `checks/check_spec_pair.py` | move | PRD and SPEC pair | pre-push hook, `ci.yml`, spec skill |
| `checks/trace_report.py` | move | criteria to tests | `dev.sh check`, deliver skill |
| `generators/banners.json`, `make_banners.py` | move | banner generator | visual-docs skill, AGENTS.md rule |
| `generators/make_diagrams.py` | move | diagram generator | visual-docs skill, AGENTS.md rule |
| `generators/bundle_docs.py` | move | NotebookLM bundle | `dev.sh bundle` |
| `generators/journey.py` | move | journey pages per case | `dev.sh journey` |
| `board/board_names.py` | move | board column names | `sync_board`, `close_gate`, `check_go_gate`, `merge_queue` (library) |
| `board/close_gate.py` | move | close rule library | `sync_board`, `check_close_gate`, `check_open_items` (library) |
| `board/sync_board.py` | move | moves cards after merge | post-merge hook, `merge-queue.yml`, board skill |
| `board/merge_queue.py` | move | one PR at a time | `merge-queue.yml`, `ci.yml`, board and close skills |
| `board/precheck.py` | move | early exit of the queue | `test_gate_ci` (AC-X2.4); kept, the owner's rule counts tests as callers |
| `board/set_models.py` | move | model fields on cards | issue, board and pick-model skills |
| `board/clean_branches.sh` | move | clean after merge | post-merge hook |
| `ci/ci_cost.py` | move | CI minutes report | `test_ci_cost`; kept, budget file |
| `ci/ci_explain.py` | move | CI summary | `ci.yml`, `nightly-run.yml` |
| `ci/release_tag.py` | move | release tags | `ci.yml`, `check_releases` (library) |
| `ci/release_notes.py` | move | release notes | `release.yml`, deliver skill |
| `ci/publish_pi.sh` | move | publish the site to the Pi | `dev.sh journey --publish`, `test_repo_layout` |
| `hooks/install-hooks.sh` | move into `hooks/` | installs the hooks | hooks and deliver skills, `test_hooks_verbose` |
| `make_deck.py`, `make_playground.py`, `check_slides.py` | stay, exempt | deck, slides and playground | [#110](https://github.com/murilobellatini/oncall-agent/issues/110); `make_playground` loses its caller when `regen_samples` goes |
| `show_report.py` | stay, exempt | report view | `dev.sh report`; [#107](https://github.com/murilobellatini/oncall-agent/issues/107) |

Count: 37 scripts now, 34 after (2 deleted, 2 merged into 1). The 4 hooks and `lib/ui.sh` stay.

## Tasks

- [ ] Tests first: `tests/unit/test_repo_clean.py` with the RC checks
- [ ] Append the always-on text to issue #1, then delete `specs/planned/` and its rows
- [ ] Delete `specs/mocks/`, the fixture, `backfill_steps.py`, `regen_samples.py`; trim `test_spec_migration.py`
- [ ] Merge `check_docstrings.py` and `check_nesting.py` into `checks/check_code.py`
- [ ] Move scripts into the four folders; fix `ROOT` and `sys.path` lines; fix paths in `.github`, hooks, `dev.sh`, skills, docs and tests
- [ ] Mock links: point at `blob/v0.58.0/...` (the last tag with the files)
- [ ] Rewrite `scripts/README.md` as the folder index; regenerate `docs/traceability.md`
- [ ] `VERSION` 0.62.0, `CHANGELOG.md`, ACs name their tests

## Risks

- About 100 files name `scripts/` paths. Mitigation: `unit/test_repo_layout` and a grep before the push.
- Scripts import siblings through `sys.path` and compute `ROOT` from their own path; moving them breaks both. Each moved file gets its import fixed and a run.
- Installed git hooks point at old paths. Re-run `scripts/hooks/install-hooks.sh` after the merge.
- Historical criteria name `test_spec_migration`; deleting the file would turn `dev.sh check` red. The file stays.
- Traceability loses the planned N1 to N4 rows; the counts change in `docs/traceability.md`.
- Merge order: #111 first (it replaces the samples that `regen_samples.py` made). Overlaps: #105 edits `clean_branches.sh`, #107 touches `show_report.py`, #110 owns the exempt files.
- The mock `deck-round2/mock1.html` is a deck mock, in `specs/mocks/`. The issue lists `specs/mocks/` for removal, so it goes; #110 is told.

## Effort

Spec: this draft. Build: about 1 day, as the issue says.
