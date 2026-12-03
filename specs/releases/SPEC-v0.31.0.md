---
type: Spec
title: SPEC v0.31.0 Automatic release tags
release: v0.31.0
version: 0.31.0
issue: 71
prd: PRD-v0.31.0.md
status: in review
---
# SPEC v0.31.0: Automatic release tags

**Issue:** [#71](https://github.com/murilobellatini/oncall-agent/issues/71) | **Version:** 0.31.0 | **PRD:** [PRD-v0.31.0](PRD-v0.31.0.md)

**Implementation model: Sonnet.** Python scripts with fakes, two workflows and a few doc edits need care but no hard design; Haiku risks mistakes in the workflow permissions, Opus is not needed.

## Facts checked

- `git tag` and `gh release list` stop at v0.13.0; `VERSION` is 0.15.0 and the `CHANGELOG` had entries for 0.13.1, 0.14.0, 0.14.1 and 0.15.0 (main later added 0.17.0, 0.18.0, 0.23.0, 0.24.0, 0.27.0 and 0.30.0, also untagged).
- `release.yml` runs only on a pushed tag; `scripts/hooks/post-merge` only deletes merged branches; the skills `close` and `board` say "tag by hand", which is why it was forgotten.
- Pushes made with the default `GITHUB_TOKEN` do not start other workflows, so a tag made by a workflow needs an explicit start of `release.yml`.
- `specs/releases/README.md` has no rows after v0.7.0; PRDs exist for every version; SPEC files exist only from the versions that added criteria.

## Test strategy

- Unit tests with fakes: the scripts take the tags, releases, `CHANGELOG` text and file list as arguments, so no network and no cost.
- `tests/unit/test_release_tag.py`, `tests/unit/test_check_releases.py`, `tests/unit/test_release_workflows.py` (reads the YAML), one case in `tests/unit/test_repo_hygiene.py`.
- Failure paths first: each rule of the check has a test that fails on purpose.
- The first real run on main is checked by hand at close.

## Acceptance criteria

### RT1 Tag and release
- **AC-RT1.1** Given a `VERSION` with no tag and a `CHANGELOG` entry, when the plan runs on main, then it creates tag `vX.Y.Z` on the merge commit and a release with the `CHANGELOG` notes. *Test: `unit/test_release_tag`*
- **AC-RT1.2** Given a tag and a release that exist, when the plan runs again, then it does nothing; given a tag without a release, it creates only the release. *Test: `unit/test_release_tag`*
- **AC-RT1.3** Given a `VERSION` with no `CHANGELOG` entry, when the plan runs, then it fails and creates nothing. *Test: `unit/test_release_tag`*
- **AC-RT1.4** Given `tag.yml` and `release.yml`, when read, then `tag.yml` runs on push to main and starts `release.yml` with the tag, and `release.yml` still runs on a pushed tag. *Test: `unit/test_release_workflows`*

### RT2 Backfill
- **AC-RT2.1** Given the `CHANGELOG` versions and the existing tags, when the plan runs, then every version without a tag is tagged in version order, at the commit that set it in `VERSION`. *Test: `unit/test_release_tag`*
- **AC-RT2.2** Given the repo history, when the plan runs, then the missing versions of the history at the time of the spec are 0.13.1 (065cfd0), 0.14.0 (a41fedc), 0.14.1 (4157abf) and 0.15.0 (612cf77), each at its own commit. *Test: `unit/test_release_tag`*
- **AC-RT2.3** Given several releases, when they are created, then only the highest version is marked latest. *Test: `unit/test_release_tag`*

### RT3 PR check
- **AC-RT3.1** Given a PR that bumps `VERSION` without a `CHANGELOG` entry for it, when checked, then it fails and names the version. *Test: `unit/test_check_releases`*
- **AC-RT3.2** Given a PR that bumps `VERSION` to a version that already has a tag, when checked, then it fails. *Test: `unit/test_check_releases`*

### RT4 Consistency check (`scripts/check_releases.py`)
- **AC-RT4.1** Given each version in `VERSION` and the `CHANGELOG`, when checked, then a missing `PRD-vX.Y.Z.md` fails. *Test: `unit/test_check_releases`*
- **AC-RT4.2** Given a version from 0.15.0 on, when checked, then a missing `SPEC-vX.Y.Z.md` fails; older versions are in a fixed list without a SPEC. *Test: `unit/test_check_releases`*
- **AC-RT4.3** Given a version, when checked, then a missing row in `specs/releases/README.md`, or in `specs/SPEC.md` when it has a SPEC, fails. *Test: `unit/test_check_releases`*
- **AC-RT4.4** Given `--remote` and a version below `VERSION` without a tag or a release, when checked, then it fails and names which is missing. *Test: `unit/test_check_releases`*
- **AC-RT4.5** Given several problems, when checked, then each prints on its own line with a count and the exit code is 1; given none, it prints `releases: ok, n versions`. *Test: `unit/test_check_releases`*
- **AC-RT4.6** Given the repo, when read, then the check runs in CI job `releases`, in `scripts/hooks/pre-push` and after the tag step of `tag.yml`. *Test: `unit/test_release_workflows`*

### RT6 Index cap
- **AC-RT6.1** Given `specs/SPEC.md`, when read, then it is an index of 60 lines or less (was 40 in AC-R2.2) that links every `SPEC-v*.md`. *Test: `unit/test_spec_migration`*

### RT5 The rule
- **AC-RT5.1** Given the constitution, when read, then it says once that tags and releases are automatic, names the check, stays within 900 words, and the `close` skill refers to it instead of tagging by hand. *Test: `unit/test_repo_hygiene`*
- **AC-RT5.2** Given a merge that bumps `VERSION`, when the workflow ends, then the tag and release exist and `gh release list` matches the `CHANGELOG`. *Test: manual (checked at close)*

## Design

### (a) How the tag and release are made

New `.github/workflows/tag.yml`, on push to main. It runs `python scripts/release_tag.py --apply`:

1. Read `VERSION` and the `CHANGELOG` versions; list remote tags and releases.
2. For each missing tag, create it with `git tag` and push it, then run `gh workflow run release.yml -f tag=vX.Y.Z` (needs `actions: write` and `contents: write`).
3. `release.yml` gets a `workflow_dispatch` input `tag`, checks out that tag and runs as today: check, tests, notes from `scripts/release_notes.py`, `gh release create`. It adds `--latest` only for the highest version.
4. Last step: `python scripts/check_releases.py --remote`. A run that leaves a gap is red.

- The tag goes on the merge commit (`github.sha`). Squash merges make one commit per PR, so it is the one that bumped `VERSION`.
- Idempotent: a re-run after a failure repairs the gap and does nothing when all is there.
- `release_tag.py` holds the logic as one pure function (`plan`), the workflow only runs it.
- The local `post-merge` hook stays as it is: it cannot tag for others.

### (b) The backfill

The same run does it, so there is one path, no manual tagging. It tags every `CHANGELOG` version without a tag at the commit that first set it in `VERSION` (`git log -S"<version>" -- VERSION`), oldest first, with notes from the `CHANGELOG`:

| Version | Commit | PR |
|---|---|---|
| v0.13.1 | 065cfd0 | tools page |
| v0.14.0 | a41fedc | #43 |
| v0.14.1 | 4157abf | #60 |
| v0.15.0 | 612cf77 | #52 |
| v0.17.0 | 4abad08 | #58 |
| v0.18.0 | ed97ad2 | #57 |
| v0.23.0 | 8ed1675 | #72 |
| v0.24.0 | 2db7d20 | #59 |
| v0.27.0 | 54edce8 | #75 |
| v0.30.0 | cbbcb9e | #77 |

- v0.31.0 itself is tagged by the same run after the merge, so eleven tags in all. Versions not yet in the `CHANGELOG` (held by other specs) are not tagged.
- Release notes come from `scripts/release_notes.py`. Old versions run `release.yml` with `tests=false`: they passed when merged.
- The release marked Latest is v0.12.0 today; the run moves it to the highest version.

### (c) The check, in order of the issue

`python scripts/check_releases.py [--remote] [--base <ref>]`

- **PR rule:** compares `VERSION` with the base branch. If it changed, the `CHANGELOG` needs its entry and no tag `vX.Y.Z` may exist.
- **Consistency:** for each version in `VERSION` and the `CHANGELOG`: PRD file; SPEC file (from 0.15.0; the older ones without a SPEC are a fixed list in the script); a row in `specs/releases/README.md`; a row in `specs/SPEC.md` when it has a SPEC.
- **Tags and releases:** with `--remote`, every version below `VERSION` needs both. The current `VERSION` is exempt in a PR (the merge creates it) and checked on main.
- **CI:** a job `releases` in `ci.yml` without `--remote`, so a PR works offline. The pre-push hook runs it the same way. `tag.yml` runs it with `--remote`.
- The backfill runs before the first strict check on main, so the old gaps never block a PR.

Failing run (what it prints today on main):

```
$ python scripts/check_releases.py --remote
releases: v0.13.1 has no tag
releases: v0.13.1 has no release
releases: v0.15.0 is missing from specs/releases/README.md
releases: failed, 3 problems
```

### (d) Docs and rule

- Constitution: the line "Tags: after merging, tag `vX.Y.Z` on `main`..." becomes one line saying tags and releases are automatic from `VERSION` and the `CHANGELOG`, and the enforcement row "Versioned releases" names `scripts/check_releases.py` and `tag.yml`. Words are traded, not added: now 899, cap 900.
- Skill `close` step 5 becomes "Tag: automatic (see constitution); check `gh release list`". Skill `board` line 30 and its description lose "tag releases".
- `specs/releases/README.md` gets rows for v0.8.0 to v0.15.0 and v0.31.0; `specs/SPEC.md` gets the v0.31.0 row.

## Decisions of the owner

1. The missing old releases are created automatically from `tag.yml` (the backfill above).
2. Versions 0.2.1 to 0.13.0 have no SPEC and stay exempt from the pair rule; history is done. Every new version from 0.15.0 on follows all rules.
3. Backfilled releases show today's date; accepted.
4. The index `specs/SPEC.md` may hold 60 lines (was 40), so each new release adds its row without trimming.
5. Tag by `GITHUB_TOKEN` plus `gh workflow run`, no personal token (default, not contested).

## Tasks

- [x] Tests first: `test_release_tag`, `test_check_releases`, `test_release_workflows`
- [x] `scripts/release_tag.py`, `tag.yml`, `release.yml` dispatch input
- [x] `scripts/check_releases.py`, CI job `releases`, pre-push step
- [x] Constitution, skills, index rows; raise the cap in `test_spec_migration` to 60
- [x] Bump `VERSION` to 0.31.0, `CHANGELOG.md`
