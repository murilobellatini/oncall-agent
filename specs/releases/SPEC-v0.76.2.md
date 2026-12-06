---
type: Spec
title: Spec v0.76.2 Main failures reach the backlog
release: v0.76.2
version: 0.76.2
issue: 145
prd: PRD-v0.76.2.md
status: in-progress
---
# SPEC v0.76.2: Main failures reach the backlog

**Issue:** [#145](https://github.com/murilobellatini/oncall-agent/issues/145) | **Version:** 0.76.2 | **PRD:** [PRD-v0.76.2](PRD-v0.76.2.md)

Small fixes, one script for the failure card. Effort: an hour.

## Test strategy

Unit tests with a fake `gh` runner (`tests/unit/test_main_failure.py`, `tests/unit/test_merge_queue.py`); one browser test at phone width (`tests/e2e/test_deck.py`). No network.

## Acceptance criteria

### MF1 Queue label
- **AC-MF1.1** Given the queue adds `needs-fix`, when it calls gh, then it uses `gh api` POST on the issue labels and never `gh pr edit`. *Test: `unit/test_merge_queue`*
- **AC-MF1.2** Given the queue removes `needs-fix`, when it calls gh, then it uses `gh api` DELETE on that label. *Test: `unit/test_merge_queue`*
- **AC-MF1.3** Given any script or workflow, when read, then none calls `gh pr edit`. *Test: `unit/test_main_failure`*

### MF2 Phone layout
- **AC-MF2.1** Given a 390 px screen and the table scrolled sideways, when the "Gate" header is checked, then it is the top element at its centre, so it can be clicked. *Test: `unit/test_main_failure`, `e2e/test_deck`*

### MF3 Failure card
- **AC-MF3.1** Given a failed run on `main`, when the step runs, then it creates one issue with the run link and sets Priority 2 and Package Delivery. *Test: `unit/test_main_failure`*
- **AC-MF3.2** Given an open issue already names the run id, when the step runs again, then it creates nothing. *Test: `unit/test_main_failure`*
- **AC-MF3.3** Given `ci.yml`, when read, then the step runs only on a failed push to `main`. *Test: `unit/test_main_failure`*

### MF4 Docs
- **AC-MF4.1** Given the issue skill, when read, then it says browser tests run only after the merge. *Test: `unit/test_main_failure`*

## Tasks

- [x] Tests first
- [x] Queue, CSS, script, CI step, skill line
