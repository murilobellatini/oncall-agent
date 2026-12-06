---
type: Spec
title: SPEC v0.51.0 Cut CI minutes
release: v0.51.0
version: 0.51.0
issue: 98
prd: PRD-v0.51.0.md
status: draft
---
# SPEC v0.51.0: Cut CI minutes

**Issue:** [#98](https://github.com/murilobellatini/oncall-agent/issues/98) | **Version:** 0.51.0 | **PRD:** [PRD-v0.51.0](PRD-v0.51.0.md)

Recommended model: Sonnet (YAML edits, one small script, one test).

One CI job on a ready PR, heavy checks only on main, nothing on drafts. GitHub bills every job as at least 1 minute, so 10 jobs of 5 to 60 seconds bill 10 to 11 minutes; one job of about 100 seconds bills 2.

## Measured cost today

100 runs of Dec 4, 280 jobs, billed minutes (each job rounded up), from the REST API:

| Workflow, event | Runs | Jobs per run | Billed per run |
|---|---|---|---|
| CI, pull request | 17 | 9.3 | 9.6 |
| CI, push to main | 3 | 6 | 6.7 |
| Open items (PR and issue events) | 44 | 1 | 1 |
| Merge queue (after every CI run) | 22 | 1 | 1 |
| Close gate | 8 | 1 | 1 |
| Tag, Release | 3, 3 | 1 | 2, 1.7 |
| Nightly (4 scenarios), hourly queue timer | per day | 4, 1 | 4, up to 24 |

Real work is small (tests 14 s, lint 17 s, types 17 s, audit 23 s, e2e 61 s, the rest under 10 s), so the bill is rounding and job count.

## Design

| Piece | Today | New |
|---|---|---|
| CI on PR | 10 jobs, also on drafts | one job `ci`, ready PRs only (`draft == false`); steps: lint, types, tests, trace, title, links, gate, spec pair, releases, open items, close gate |
| Edit of the PR text | 4 jobs | same job, install and tests skipped: about 30 s, 1 minute |
| CI on main | 6 jobs + tag + release + queue | one job: the PR steps plus e2e, pip-audit, gitleaks, tag step, board sync |
| Draft PR | full CI | none. Pre-push runs lint, types, tests, releases, gate, spec pair; the gate step at `ready_for_review` checks In Development |
| Open items, close gate | own workflows | steps of `ci`. The issue-event trigger shrinks to `edited` with an `if` on the text `Check before closing` |
| Tag, release | tag waits up to 20 min, release reruns tests | tag is a step on main, no waiting loop; release runs on tag or by hand with `tests=false`; the remote consistency check moves to nightly and manual |
| Merge queue | after every CI run, plus hourly timer | step at the end of `ci` on a ready PR; no timer; `workflow_dispatch` stays |
| Concurrency | one group per PR and text or code | one group per PR, cancel in progress |
| Nightly real run | daily, 4 jobs | schedule removed until Dec 8; `workflow_dispatch` stays, one job loops the scenarios |
| Dependabot | weekly, 2 ecosystems | `open-pull-requests-limit: 0` until Dec 8, then monthly |

**Path filters: none.** A workflow skipped by a path filter leaves no check, and `checks_state` in the merge queue reads "no checks" as pending, so a docs-only PR would wait forever. One cheap job always runs instead. `main` is unprotected ([#74](https://github.com/murilobellatini/oncall-agent/issues/74)), so a skipped check cannot block a merge, but the queue still needs a result.

## Before and after

One PR: opened as draft, 2 pushes, 2 description edits, made ready, merged. Billed minutes, estimated from the measured averages (code run 11, text run 4, small workflows 1 each).

| Step | Runs before | Min before | Runs after | Min after |
|---|---|---|---|---|
| Draft open, 2 pushes | 3 code runs + open items + close gate | 33 + 4 | 0 | 0 |
| 2 edits | 2 text runs + open items + close gate | 12 | 0 on draft | 0 |
| Ready | code run + open items + close gate | 13 | 1 `ci` run | 2 |
| Queue after each CI run | about 6 | 6 | inside `ci` | 0 |
| Push to main, tag, release | CI 7 + tag 2 + release 2 + queue 1 | 12 | one main job | 4 |
| One fix push after ready | code run | 11 | `ci` | 2 |
| **Total per PR** | | **about 80** | | **about 8** |
| Nightly, 30 days | 4 per night | 120 | paused | 0 |
| Hourly timer, worst case | 24 per day | 720 | removed | 0 |
| Dependabot PRs (about 2 per week) | 2 x 9.6 | about 80 per month | paused | 0 |

Budget: 200 minutes left this month is about 25 PRs. Usage resets on Jan 1.

## Decision: the repo goes public

Owner's answer: public (standard runners are then free). The cheap design stays anyway, so it also holds if the repo goes private again. The options below are the original analysis.

### Options

| Option | For | Against |
|---|---|---|
| Stay private (recommended) | nothing to review before Dec 7; this design already fits 200 minutes | minutes stay limited |
| Go public ([#22](https://github.com/murilobellatini/oncall-agent/issues/22)) | standard runners are free and unlimited | needs the IP and history check first ([#7](https://github.com/murilobellatini/oncall-agent/issues/7)); a rushed publish is the bigger risk |

The interview demo runs locally and on the Pi, so it does not depend on Actions either way. The owner's answer goes in an ADR via the `decide` skill.

## Risks and rollback

- **Merge queue and sync read CI results.** A draft has no checks, so it is never queued (queue skips drafts anyway). A ready PR gets `ci` at `ready_for_review`. A cancelled run (concurrency) must not read as red: AC-K3.2 tests the rollup.
- **Fewer checks on a PR.** Browser tests, audit and gitleaks run after the merge, so a finding appears on main. They also run nightly and by hand; pre-push covers lint, types and tests locally.
- **Board token steps in a fork or without a secret** skip with a notice, as today.
- **Rollback:** one `git revert` of the squash commit restores the 10 jobs and the workflows. Re-enable the nightly cron and Dependabot by restoring two lines each. Nothing in the repo data changes.

## Test strategy

Unit tests only, no network, no cost: `tests/unit/test_ci_cost.py` reads `.github/workflows/*.yml` and `.github/ci-budget.json` (expected minutes per job and a reason per workflow allowed on pull requests). `scripts/ci_cost.py` prints the table; `--measure` compares it with the REST data by hand, never in CI. Edge cases: a new workflow on `pull_request` without an entry fails; a second job in `ci` raises the estimate and fails over 5; a cron added fails.

## Acceptance criteria

### K1 One job, small bill
- **AC-K1.1** Given `ci.yml`, when read, then it has one job on `pull_request`, skipped for drafts, and the heavy steps (e2e, pip-audit, gitleaks) run only on push, schedule or manual. *Test: removed (script deleted in v0.76.0, #109)*
- **AC-K1.2** Given the budget file, when `scripts/ci_cost.py` sums the PR path (every workflow on `pull_request`), then it is 5 billed minutes or less, and a draft PR path is 0. *Test: removed (script deleted in v0.76.0, #109)*
- **AC-K1.3** Given `ci.yml` on a PR event, when the PR text is edited, then install, lint, types and tests are skipped and only the text checks run. *Test: removed (script deleted in v0.76.0, #109)*

### K2 Report
- **AC-K2.1** Given the workflows, when `scripts/ci_cost.py` runs, then it prints per workflow the triggers, jobs, expected billed minutes and whether it runs on pull requests. *Test: removed (script deleted in v0.76.0, #109)*
- **AC-K2.2** Given a workflow on `pull_request` with no reason in the budget file, or a job missing from it, when the test runs, then it fails. *Test: removed (script deleted in v0.76.0, #109)*
- **AC-K2.3** Given any workflow, when read, then there is no `schedule` trigger unless the budget file allows it (nightly and Dependabot paused until Dec 8). *Test: removed (script deleted in v0.76.0, #109)*

### K3 Folded workflows keep their rules
- **AC-K3.1** Given `ci.yml`, when read, then it runs the open-items, close-gate, spec-pair, releases, links, title and build-gate scripts with the same flags as before, and the build gate passes `--draft` only on drafts. *Test: removed (script deleted in v0.76.0, #109)*
- **AC-K3.2** Given a rollup with a cancelled `ci` run followed by a green one, when `checks_state` reads it, then it is green, and a draft with no checks is never eligible for the queue. *Test: `unit/test_merge_queue`*
- **AC-K3.3** Given `merge-queue.yml`, when read, then it has no `workflow_run` or `schedule`, only `workflow_dispatch`; `ci.yml` runs the queue step on a ready PR and the tag step on main. *Test: `unit/test_merge_queue_workflow`, `unit/test_release_workflows`*

### K4 Paused, not removed
- **AC-K4.1** Given `nightly-run.yml`, when read, then it keeps `workflow_dispatch` and has no `schedule`. *Test: removed (script deleted in v0.76.0, #109)*
- **AC-K4.2** Given `dependabot.yml`, when read, then both ecosystems keep their entry with `open-pull-requests-limit: 0`. *Test: removed (script deleted in v0.76.0, #109)*

## Mock

Output of `scripts/ci_cost.py` after the build (sample):

```
workflow        on                        jobs  billed  on PR
ci              push, pull_request          1    2 (PR) 4 (main)  yes, ready only
merge-queue     workflow_dispatch           1    1       no
nightly-run     workflow_dispatch           1    1       no
open-items      issues(edited)              1    1       no
release         push tags, dispatch         1    1       no
PR path: 2 min (limit 5)   draft PR path: 0
```

## Tasks

- [x] Tests first
- [x] `.github/ci-budget.json`, `scripts/ci_cost.py`, PyYAML in `requirements-dev.txt`
- [x] Rewrite `ci.yml`; shrink `open-items.yml`, `merge-queue.yml`, `nightly-run.yml`, `tag.yml`, `release.yml`, `dependabot.yml`; delete `close-gate.yml`
- [x] Adapt `test_gate_ci`, `test_release_workflows`, `test_dev_reuse`, `test_check_nesting`, `ci_explain.py`
- [x] Bump `VERSION`, `CHANGELOG.md`
