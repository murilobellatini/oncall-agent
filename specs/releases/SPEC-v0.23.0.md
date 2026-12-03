---
type: Spec
title: SPEC v0.23.0 Merge queue for pull requests
release: v0.23.0
version: 0.23.0
issue: 70
prd: PRD-v0.23.0.md
status: in review
---
# SPEC v0.23.0: Merge queue for pull requests

**Issue:** [#70](https://github.com/murilobellatini/oncall-agent/issues/70) | **Version:** 0.23.0 | **PRD:** [PRD-v0.23.0](PRD-v0.23.0.md)

**Recommended model for the build:** Sonnet. One script with clear rules and fakes for `gh`; Haiku risks missing the failure paths, Opus is more than needed.

## Answer: does GitHub's merge queue work here?

No. This repo is [user-owned](https://github.com/murilobellatini/oncall-agent), private and on the free plan.

- [GitHub's docs](https://docs.github.com/en/enterprise-cloud@latest/pull-requests/how-tos/merge-and-close-pull-requests/merging-a-pull-request-with-a-merge-queue) limit merge queues to public repos owned by an organization, or private repos owned by an organization on Enterprise Cloud. The [GA announcement](https://github.blog/changelog/2023-07-12-pull-request-merge-queue-is-now-generally-available/) says the same.
- A queue is switched on in a branch protection rule or a [ruleset](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets), and rulesets are listed for Team and Enterprise plans, not Free (private repo). Issue [#9](https://github.com/murilobellatini/oncall-agent/issues/9) agrees: `main` is unprotected.
- Making the repo public (issue [#22](https://github.com/murilobellatini/oncall-agent/issues/22)) is not enough: it must also move to an organization. The docs do not mention user-owned repos at all, so we treat them as not supported (to verify once by trying the setting; we found no page that says yes).

## Decision note

| Option | Effort | Risk | Fit |
|---|---|---|---|
| A. GitHub merge queue (move to an organization, public or Enterprise) | medium, plus a move of the repo and the board | links, token and project break; paid if private | best, native |
| B. Own queue: `scripts/merge_queue.py` and a workflow | small | we maintain it; a bug could merge wrongly | works today, free |
| C. Owner merges by hand, in order | none | slow, the agents wait | the status quo |

**Recommend B.** It is the only option that works on this repo without a move. Stop rule: if the repo goes to an organization, replace the script by GitHub's queue and a ruleset. We give up: GitHub's merge trains and "merge group" CI, and a platform-enforced rule; our queue is a rule the script keeps, and `main` stays unprotected, so a human can still bypass it. Go with B, pick another, or drop?

## Test strategy

- Unit tests with fakes: the script takes the PRs, the card statuses, the `Queue` numbers and the check results as arguments, and a fake `gh` runner records the calls. No network, no cost.
- `tests/unit/test_merge_queue.py`: order, skips, the merge step, hand-back, failures. `tests/unit/test_merge_queue_workflow.py`: the YAML has the lock, the triggers and the token. Wording of the constitution and skills in `tests/unit/test_repo_hygiene.py`.
- Failure paths first: red, pending, conflict, missing token, a card not in In Development.
- Checked by hand at close: the real GitHub run on two test PRs (needs the token).

## Acceptance criteria

### Q1 Which PRs, in which order
- **AC-Q1.1** Given open PRs, when the queue is built, then only non-draft PRs that close an issue whose card is In Development are in it. *Test: `unit/test_merge_queue`*
- **AC-Q1.2** Given queued PRs, when ordered, then they sort by the card's `Queue` number, then `Priority`, then PR number; a PR without a `Queue` number goes last. *Test: `unit/test_merge_queue`*

### Q2 Safe merge, one at a time
- **AC-Q2.1** Given a queue, when a run starts, then it merges at most one PR and re-reads the state before the next. *Test: `unit/test_merge_queue`*
- **AC-Q2.2** Given a PR behind `main`, when it is next, then the branch is updated with `main` (merge, no force push) and the run ends; the next run continues after CI. *Test: `unit/test_merge_queue`*
- **AC-Q2.3** Given a PR whose checks are pending or red, when it is next, then it is not merged; red also gets a comment once and goes back to its agent. *Test: `unit/test_merge_queue`*
- **AC-Q2.4** Given a PR that is up to date and green, when it is next, then it is squash-merged with the PR title and `scripts/sync_board.py` runs. *Test: `unit/test_merge_queue`*
- **AC-Q2.5** Given the token is missing or `gh` fails, when the run starts, then nothing is merged and the script exits non-zero with one line saying why. *Test: `unit/test_merge_queue`*
- **AC-Q2.6** Given two green PRs that both edit `CHANGELOG.md` and `VERSION`, when the queue runs twice, then both land in order with no manual step. *Test: `unit/test_merge_queue`*

### Q3 Conflicts go back
- **AC-Q3.1** Given a PR that cannot be updated because of a conflict, when it is next, then the queue never edits it, comments once (names the files, asks the agent to merge `main` and push), sets the card's `Waiting on`, and moves on to the next PR. *Test: `unit/test_merge_queue`*
- **AC-Q3.2** Given a PR already handed back and unchanged, when the queue runs again, then it is skipped with no second comment. *Test: `unit/test_merge_queue`*

### Q4 Where it runs
- **AC-Q4.1** Given the workflow, when read, then it runs on CI success, on a timer and by hand, uses one `concurrency` group without cancel, and uses `BOARD_TOKEN`. *Test: `unit/test_merge_queue_workflow`*
- **AC-Q4.2** Given `--dry-run`, when run, then it prints what it would do and changes nothing. *Test: `unit/test_merge_queue`*

### Q5 Agents and docs
- **AC-Q5.1** Given the constitution and skills `board` and `close`, when read, then each says an agent is done at a green, ready PR, may wait but need not, and the queue merges; the constitution stays at 900 words or fewer. *Test: `unit/test_repo_hygiene`*
- **AC-Q5.2** Given the issue, when closed, then it links the answer on GitHub's queue and the decision line is in `docs/decisions.md`. *Test: manual (checked at close)*

## Design (own queue)

### (a) Where the order comes from

- New board number field `Queue` (owner sets it; lowest first). Reason: `gh project item-list` gives no reliable column position, and `Priority` ranks work, not merge order.
- Ties and gaps: `Queue`, then `Priority` (1 first), then the lower PR number. No `Queue` means last.
- Queued means: PR is not a draft, it closes issue #n, and the card of #n is In Development. Gate 1 stays the owner's move; no extra label.

### (b) One run

`python scripts/merge_queue.py [--dry-run]`

1. Read PRs (`gh pr list --json number,isDraft,body,mergeStateStatus,statusCheckRollup,headRefName`) and the board items; build the ordered queue.
2. Take the first PR. By `mergeStateStatus`:
   - `DIRTY` (conflict): hand back (see c), go to the next PR.
   - `BEHIND`: `gh pr update-branch <n>` (merges `main` into the branch, no force push), then end the run. CI restarts; the workflow runs again when it finishes.
   - checks pending: end the run (wait).
   - checks red: comment once, hand back like a conflict, next PR.
   - `CLEAN` and green: `gh pr merge <n> --squash`, then `python scripts/sync_board.py`, then end the run (the next PR is now behind, so the next run updates it).
3. One merge per run, always. A merge changes `main`, so every later PR is re-read, never trusted from before.

Two PRs that both edit the changelog: PR1 merges; PR2 becomes `BEHIND`; the queue updates it; if both added lines to the same spot the update conflicts and PR2 goes back to its agent (the changelog rule: append at the top, one entry per version, keeps most merges clean). This is the one place work can still come back, by design.

### (c) Hand-back and failing safely

- Comment text (once, marker `<!-- merge-queue -->` so a rerun can see it): `The queue could not merge this PR: conflict in <files>. Merge main, fix, push. It re-enters the queue by itself.` Fill the card's `Waiting on` with `agent: conflict`; clear it when the PR merges.
- The queue never resolves, rebases or force pushes. It only calls `update-branch` and `merge --squash`.
- Safe defaults: no token, a failed `gh` call, an unknown state or a missing `Queue` read means do nothing and exit 1 with one line. `--dry-run` prints the plan. A hand-merged PR is fine: the next run just re-reads.
- Concurrency: the workflow group `merge-queue` has `cancel-in-progress: false`, so two runs never merge together; the script also stops if a merge happened in the last minute (seen in the PR list).
- Red checks block nothing on an unprotected `main`; the queue is the guard, so it refuses red and unknown checks.
- Decision for the owner: on a conflict the queue skips to the next PR (issue text says "stops at the first conflict").

### (d) Where it runs

- `.github/workflows/merge-queue.yml`: `on: workflow_run` of CI (completed, success), `schedule` every 15 minutes, `workflow_dispatch`. A step runs `python scripts/merge_queue.py` with `BOARD_TOKEN`; GitHub's default token would start no CI run after `update-branch`.
- The same script runs locally (`board` skill step "Merge") when the owner asks; one script, one rule.
- A hook was rejected: hooks run on one machine and only when an agent is alive, which is the waiting we remove.

### (e) Agent definition of done

Green PR, ready for review, card in In Development: stop. The agent may keep watching CI but nothing requires it. If the PR comes back with a conflict comment, the agent merges `main`, pushes, and stops again. Written once in the constitution; `board` step 4 and `close` step 1 point to the queue.

## Mock

A run with two green PRs (#71 and #72, both edit `CHANGELOG.md`):

```
$ python scripts/merge_queue.py
queue: #71 (Queue 1), #72 (Queue 2)
queue: #71 green and up to date, squash-merged
sync: #70: In Development -> Acceptance
queue: done for this run
...next run, after #72 is updated and CI is green...
queue: #72 green and up to date, squash-merged
```

A conflict:

```
queue: #73 conflicts with main in CHANGELOG.md, handed back with a comment
queue: #74 green and up to date, squash-merged
```

## Open questions for the owner

1. **Own queue now or wait for an organization?** A: build B now. B: move to an organization first. Recommend A.
2. **On a conflict, skip or stop?** A: skip to the next PR. B: stop the whole queue (the issue text). Recommend A.
3. **Order field.** A: new `Queue` number on the board. B: board column position (not in the API). Recommend A.

## Tasks

- [ ] Tests first: `test_merge_queue`, `test_merge_queue_workflow`, wording case in `test_repo_hygiene`
- [ ] `scripts/merge_queue.py` and `.github/workflows/merge-queue.yml`
- [ ] `Queue` board field; constitution (trim to stay at 900 words), skills `board` and `close`
- [ ] `docs/decisions.md` line, `VERSION` 0.23.0, `CHANGELOG.md`
