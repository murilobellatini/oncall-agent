---
type: PRD
title: PRD v0.48.0 Cut CI minutes
release: v0.48.0
version: 0.48.0
issue: 98
spec: SPEC-v0.48.0.md
status: draft
backfilled: false
---
# PRD v0.48.0: Cut CI minutes

**Issue:** [#98](https://github.com/murilobellatini/oncall-agent/issues/98) | **Version:** 0.48.0 | **SPEC:** [SPEC-v0.48.0](SPEC-v0.48.0.md)

**Problem:** the account is at about 1,800 of 2,000 free Actions minutes. A pull request run bills 9.6 minutes on average (10 jobs, each rounded up to 1 minute, for about 2.5 minutes of real work), and small workflows add 1 minute per event. The repo is private, so every minute counts until the interview on Dec 7.
**Goal:** a pull request costs at most 5 billed minutes in total (target 2 per run, about 10 per PR including merge), draft PRs cost 0, and a script prints the expected minutes per workflow.

## Scope

- One CI job with steps instead of 10 jobs; lint, types, tests, trace and the text checks on a ready PR
- Browser tests, pip-audit and gitleaks on push to main, nightly and by hand
- No CI on draft PRs; the pre-push hook stays the gate
- Open items, close gate, tag and merge queue become steps of that job or fire only on their exact event
- Nightly real-model run and Dependabot paused until Dec 8, still runnable by hand
- `scripts/ci_cost.py` and a test that report billed minutes and list workflows on pull requests

**Out of scope:** making the repo public (owner decision in the SPEC), branch protection ([#74](https://github.com/murilobellatini/oncall-agent/issues/74)), changing what the checks test.

## Tasks

- [ ] Tests first in `tests/unit/test_ci_cost.py`
- [ ] `.github/ci-budget.json` and `scripts/ci_cost.py`
- [ ] Fold the workflows, pause nightly and Dependabot
- [ ] Adapt the tests that name old jobs; `VERSION` 0.48.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-K1.1 to AC-K4.2 in [SPEC-v0.48.0](SPEC-v0.48.0.md).

## Acceptance

A PR run bills under 5 minutes in the [CI runs](https://github.com/murilobellatini/oncall-agent/actions/workflows/ci.yml) and the month stays under 2,000 in the [billing usage](https://github.com/settings/billing/summary) (owner).

## Evidence

Filled at release: `scripts/ci_cost.py` output, CI run, billing screenshot.
