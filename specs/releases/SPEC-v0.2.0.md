---
type: Spec
title: SPEC v0.2.0 Paging rule and tool contract
release: v0.2.0
version: 0.2.0
prd: PRD-v0.2.0.md
status: done
backfilled: true
---
# SPEC v0.2.0: Paging rule and tool contract

**PRD:** [PRD-v0.2.0](PRD-v0.2.0.md) | **Version:** 0.2.0. Moved here from the former single `specs/SPEC.md`; ids did not change.

## Test strategy

Every criterion names its test. Tests run locally with fakes: no network, no cost.

## Acceptance criteria

### S4 Paging rule (part)
- **AC4.1** Paging is denied before a safe fix was attempted, except in the last 2 steps. *Test: `unit/test_contract`* (new in v0.2.0)

### S6 Tool contract as given in the PDF (v0.2.0)
- **AC6.1** `get_service_dependencies` returns `list[str]`; `get_runbook` returns `str`. *Test: `unit/test_contract`*
- **AC6.2** `rollback_deployment`, `restart_service`, `scale_out` return `{"success": bool}`; `page_oncall` returns `None`. *Test: `unit/test_contract`*

## Tasks

- [x] Paging rule AC4.1 and tool return types S6 tested in `unit/test_contract`
