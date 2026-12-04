---
type: Spec
title: SPEC v0.42.0 Root README on the landing page
release: v0.42.0
version: 0.42.0
issue: 87
prd: PRD-v0.42.0.md
status: done
---
# SPEC v0.42.0: Root README on the landing page

**Issue:** [#87](https://github.com/murilobellatini/oncall-agent/issues/87) | **Version:** 0.42.0 | **PRD:** [PRD-v0.42.0](PRD-v0.42.0.md)

Recommended model: Sonnet. Extends [SPEC-v0.36.0](SPEC-v0.36.0.md).

## Test strategy

Unit tests on plain files, no network, no cost: `tests/unit/test_repo_layout.py`. The landing page itself is checked by the owner.

## Acceptance criteria

### LP1 Root README wins
- **AC-LP1.1** Given the tracked files, when listed, then `.github/` holds no `README*.md`, so GitHub falls back to the root `README.md`. *Test: `unit/test_repo_layout::test_github_folder_has_no_readme_so_the_root_readme_is_the_landing_page`*
- **AC-LP1.2** Given each top-level folder, when checked, then it has an index that names its one job: `README.md`, or `INDEX.md` for `.github`. Root `README.md` exists. *Test: `unit/test_repo_layout::test_each_folder_readme_names_its_one_job`*
- **AC-LP1.3** Given `README.md`, `AGENTS.md` and `docs/README.md`, when their links are checked, then none points to `.github/README.md`, and `.github/INDEX.md` is linked. *Test: `unit/test_repo_layout::test_no_doc_links_the_old_github_readme_and_the_index_is_linked`*

## Tasks

- [x] Tests first
- [x] `git mv .github/README.md .github/INDEX.md`, fix `README.md` link, test helper for the index name
- [x] `VERSION` 0.42.0, `CHANGELOG.md`, ACs name their tests
