---
type: PRD
title: PRD v0.16.0 No deep nesting in code
release: v0.16.0
version: 0.16.0
issue: 53
spec: SPEC-v0.16.0.md
status: in review
backfilled: false
---
# PRD v0.16.0: No deep nesting in code

**Issue:** [#53](https://github.com/murilobellatini/oncall-agent/issues/53) | **Version:** 0.16.0 | **SPEC:** [SPEC-v0.16.0](SPEC-v0.16.0.md)

**Problem:** readability is our top quality, but nothing limits nesting. A read-only scan finds 9 of 229 functions nested 3 levels deep or more, one at 4.
**Goal:** one constitution rule, a check in CI and pre-push that fails any function nested deeper than 2 levels, and the 9 offenders refactored, each in its own small PR. End state: 0 offenders, 0 allowed exceptions.

## The rule

At most 2 levels of nesting, early returns, one job per function, no repeated logic; extract a named method instead of nesting.

| Readability goal | Rule | Checked by |
|---|---|---|
| Read top to bottom without a mental stack | At most 2 levels of nesting | Script, fails the build |
| Failure cases leave early | Early returns (guard clauses) | Follows from the depth limit; reviewed |
| A function tells one story | One job per function (SRP) | Depth limit and the 70 line limit push to split; reviewed |
| Say a thing once | No repeated logic (DRY) | Reviewed, not mechanical |
| A name replaces a comment | Extract a named method | Reviewed; the check message says it |

Only the depth is mechanical. A check for SRP or DRY would produce false alarms, so those stay a review habit, named in the rule.

## Scope

- The rule in [CONSTITUTION.md](../../CONSTITUTION.md), stated once, with a row in its enforcement map (it replaces and condenses sentences, see the SPEC)
- `scripts/check_nesting.py`, a small AST check like `check_docstrings.py`, run in CI job `lint` and in pre-push
- Refactor of the 9 offenders, one concern per PR, see the plan in the SPEC
- The `refactor` PRs follow the existing rules: no behaviour change, tests stay green

**Out of scope:** SRP and DRY detection by tool, a general complexity score, changing behaviour, new dependencies.

## Tasks

- [ ] Tests first: `tests/unit/test_check_nesting.py`
- [ ] `scripts/check_nesting.py` with a shrinking baseline list
- [ ] CI step and pre-push line
- [ ] Constitution rule, map row and the words freed to stay at 900 or less
- [ ] Refactor PRs 2 to 9 (one per file), each removes its baseline entry
- [ ] Last PR: empty baseline, bump `VERSION` to 0.16.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-N1.1 to AC-N5.2 in [SPEC-v0.16.0](SPEC-v0.16.0.md): the rule, the check, the wiring, the refactor, the docs.

## Risks

- A refactor changes behaviour. Each PR keeps the tests green and touches one file.
- The depth rule counts try and with blocks, so some tidy code needs a small extra function. That is the point.
- The check lands before the refactors, so a baseline list hides 9 offenders for a while. It can only shrink, a test proves it.

## Acceptance

All AC-N criteria pass in the [traceability report](../../docs/traceability.md); `python scripts/check_nesting.py` prints `ok, 0 over the limit`.

## Evidence

Filled at release.
