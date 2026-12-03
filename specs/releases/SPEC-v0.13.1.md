---
type: Spec
title: SPEC v0.13.1 The nine tools on one page
release: v0.13.1
version: 0.13.1
prd: PRD-v0.13.1.md
status: done
backfilled: true
---
# SPEC v0.13.1: The nine tools on one page

**PRD:** [PRD-v0.13.1](PRD-v0.13.1.md) | **Version:** 0.13.1. Moved here from the former single `specs/SPEC.md`; ids did not change.

## Test strategy

Every criterion names its test. Tests run locally with fakes: no network, no cost.

## Acceptance criteria

### T1 The nine tools on one page (v0.13.1)
- **AC-T1.1** `docs/tools.md` lists every tool in the registry. *Test: `unit/test_tools_page`*
- **AC-T1.2** The page is linked from the README and from the slides. *Test: `unit/test_tools_page`*

## Tasks

- [x] `docs/tools.md` generated from the registry and linked (T1)
