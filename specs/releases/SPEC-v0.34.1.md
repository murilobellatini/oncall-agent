---
type: Spec
title: SPEC v0.34.1 Fix the Tag workflow
release: v0.34.1
version: 0.34.1
issue: 71
prd: PRD-v0.34.1.md
status: done
---
# SPEC v0.34.1: Fix the Tag workflow

**Issue:** [#71](https://github.com/murilobellatini/oncall-agent/issues/71) | **Version:** 0.34.1 | **PRD:** [PRD-v0.34.1](PRD-v0.34.1.md)

The default workflow token could not `git push` a tag, so the run stopped at the first missing version. Format: `**AC-id** text. *Test: `file`*`.

## Test strategy

- Unit tests only, in `tests/unit/test_release_tag.py`: no network, no cost. The real run is checked after the merge.

## Acceptance criteria

- **AC-RT7.1** `apply` creates a tag with `gh api git/refs` and never with `git push`, then starts `release.yml`. *Test: `tests/unit/test_release_tag.py::test_apply_creates_the_tag_through_the_rest_api_not_git_push`*.
- **AC-RT7.2** A failing command raises with its error text. *Test: `tests/unit/test_release_tag.py::test_sh_error_shows_the_command_output`*.

## Tasks

- [x] Tests first, then the change in `scripts/release_tag.py`
- [x] Bump `VERSION` to 0.34.1, `CHANGELOG.md`
