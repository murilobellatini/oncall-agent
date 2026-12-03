---
type: PRD
title: PRD v0.23.0 Merge queue for pull requests
release: v0.23.0
version: 0.23.0
issue: 70
spec: SPEC-v0.23.0.md
status: in progress
backfilled: false
---
# PRD v0.23.0: Merge queue for pull requests

**Issue:** [#70](https://github.com/murilobellatini/oncall-agent/issues/70) | **Version:** 0.23.0 | **SPEC:** [SPEC-v0.23.0](SPEC-v0.23.0.md)

**Problem:** agents wait for CI and merge their own PRs, and parallel PRs that touch `CHANGELOG.md` and `VERSION` clash. The owner cannot set the merge order.
**Goal:** an agent pushes a green PR and stops. A queue merges ready PRs one at a time in the owner's order, with zero manual steps for two green PRs that both edit the changelog. A conflict goes back to its agent.

## Scope

- Answer first, with sources: GitHub's own merge queue does not fit this repo (user-owned, private, free plan). See the decision note in the SPEC.
- Fallback `scripts/merge_queue.py`: takes ready PRs of cards in In Development, orders them by the board field `Queue`, updates the branch, waits for green, squash-merges, runs `scripts/sync_board.py`
- A workflow `merge-queue.yml` runs it (on CI success, on a timer, by hand); the board skill can run it too
- A conflicting PR is never fixed by the queue: it gets a comment, goes back to its agent, and the queue moves on
- Definition of done for an agent: PR green and ready, then stop (it may wait, it need not). Written once in the constitution, the `board` and `close` skills
- Re-check GitHub's queue if the repo moves to an organization (issue [#22](https://github.com/murilobellatini/oncall-agent/issues/22) public is not enough)

**Out of scope:** branch protection and rulesets (paid plan, issue [#9](https://github.com/murilobellatini/oncall-agent/issues/9)), resolving conflicts, merge trains that test PRs together, moving a card into In Development.

## Tasks

- [ ] Tests first: `test_merge_queue`, `test_merge_queue_workflow`, wording case in `test_repo_hygiene`
- [ ] `scripts/merge_queue.py` (order, update, wait, merge, hand back, sync)
- [ ] `.github/workflows/merge-queue.yml` and the `Queue` board field
- [ ] Constitution, skills `board` and `close`, `docs/decisions.md` say it once
- [ ] Bump `VERSION` to 0.23.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-Q1.1 to AC-Q5.1 in [SPEC-v0.23.0](SPEC-v0.23.0.md): order, safe merge, conflict hand-back, agent done, the answer on GitHub's queue.

## Risks

- A red check does not block a merge while `main` is unprotected; the script itself refuses red, but a human merge can still bypass it.
- The queue needs `BOARD_TOKEN` (project scope, write to PRs); without it the job stops and says so.
- A merge made with the default Actions token starts no CI run, so the script updates branches with `BOARD_TOKEN`.

## Acceptance

All AC-Q criteria pass in the [traceability report](../../docs/traceability.md); two green PRs that both edit `CHANGELOG.md` land in order in a dry run on a test repo or by the tests' fake.

## Evidence

Filled at release.
