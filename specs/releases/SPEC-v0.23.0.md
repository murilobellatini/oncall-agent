---
type: Spec
title: SPEC v0.23.0 Merge queue for pull requests
release: v0.23.0
version: 0.23.0
issue: 70
prd: PRD-v0.23.0.md
status: approved
---
# SPEC v0.23.0: Merge queue for pull requests

**Issue:** [#70](https://github.com/murilobellatini/oncall-agent/issues/70) | **Version:** 0.23.0 | **PRD:** [PRD-v0.23.0](PRD-v0.23.0.md)

**Recommended model for the build:** Sonnet. One script with clear rules and fakes for `gh`; Haiku risks missing the failure paths, Opus is more than needed.

**Owner decisions:** build our own queue; FIFO order (the `Queue` number is the order a PR was queued); a conflict skips that PR; skipped PRs get `needs-fix` and a sub-agent fixes and re-queues them; an agent is done at a green, queued PR.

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

**Recommend B.** It is the only option that works on this repo without a move. Stop rule: if the repo goes to an organization, replace the script by GitHub's queue and a ruleset. We give up: GitHub's merge trains and "merge group" CI, and a platform-enforced rule; our queue is a rule the script keeps, and `main` stays unprotected, so a human can still bypass it. The owner chose B.

## Test strategy

- Unit tests with fakes: pure functions take the PRs, cards and checks as data; a fake `Gh` records every call. No network, no cost.
- `tests/unit/test_merge_queue.py`: queueing, order, the merge step, hand-back, failures. `tests/unit/test_merge_queue_workflow.py`: lock, triggers, token. Wording of the constitution and skills in `tests/unit/test_repo_hygiene.py`.
- Failure paths first: red, pending, conflict, missing token, a card not in In Development.
- Checked by hand at close: the real run on two test PRs (needs the token).

## Acceptance criteria

### Q1 Which PRs, in which order
- **AC-Q1.1** Given open PRs, when the queue is built, then only non-draft PRs that close an issue whose card is In Development, and carry no `needs-fix` label, are in it. *Test: `unit/test_merge_queue`*
- **AC-Q1.2** Given eligible PRs, when queued, then a PR gets the next `Queue` number on its card (highest plus one) once; a PR keeps its number across runs; the order is the number, first in first out. *Test: `unit/test_merge_queue`*
- **AC-Q1.3** Given `--enqueue <pr>`, when run, then the card gets the next number and the `needs-fix` label is removed, so a fixed PR re-enters at the end. *Test: `unit/test_merge_queue`*

### Q2 Safe merge, one at a time
- **AC-Q2.1** Given a queue, when a run starts, then it merges at most one PR and ends, so the next run re-reads the state. *Test: `unit/test_merge_queue`*
- **AC-Q2.2** Given the first PR is behind `main`, when it is next, then the branch is updated with `main` (merge, no force push) and the run ends. *Test: `unit/test_merge_queue`*
- **AC-Q2.3** Given the first PR has pending or no checks, when it is next, then the run ends without merging and without skipping ahead. *Test: `unit/test_merge_queue`*
- **AC-Q2.4** Given the first PR is up to date and green, when it is next, then it is squash-merged and `scripts/sync_board.py` runs. *Test: `unit/test_merge_queue`*
- **AC-Q2.5** Given no token or a failing `gh`, when a run starts, then nothing is merged and it exits 1 with one line why. *Test: `unit/test_merge_queue`*
- **AC-Q2.6** Given two green PRs that both edit different lines of `CHANGELOG.md`, when the queue runs until empty, then both land in order with no manual step. *Test: `unit/test_merge_queue`*
- **AC-Q2.7** Given `--dry-run`, when run, then it prints the plan and changes nothing. *Test: `unit/test_merge_queue`*

### Q3 Conflicts and red go back for a fix
- **AC-Q3.1** Given a PR in conflict, with red checks, or whose update fails, when it is next, then the queue never edits it, adds the label `needs-fix`, comments once (cause, files, what to do), and moves on to the next PR. *Test: `unit/test_merge_queue`*
- **AC-Q3.2** Given a PR with `needs-fix`, when the queue runs again, then it is skipped and not commented again. *Test: `unit/test_merge_queue`*
- **AC-Q3.3** Given a run that ends with `needs-fix` PRs, when it finishes, then it prints one line per PR (`fix: #n <cause>`) and `--needs-fix` lists the numbers, so the board skill starts a sub-agent per PR. *Test: `unit/test_merge_queue`*

### Q4 Where it runs
- **AC-Q4.1** Given the workflow, when read, then it runs on CI success, on a timer and by hand, uses one `concurrency` group without cancel, and uses `BOARD_TOKEN`. *Test: `unit/test_merge_queue_workflow`*

### Q5 Agents and docs
- **AC-Q5.1** Given the constitution and skills `board` and `close`, when read, then each says an agent is done at a green, queued PR, may wait but need not, and the queue merges; the constitution stays at 900 words or fewer. *Test: `unit/test_repo_hygiene`*
- **AC-Q5.2** Given the board skill, when read, then it says to start a sub-agent per `needs-fix` PR that fixes on top of `main`, pushes and re-queues with `--enqueue`. *Test: `unit/test_repo_hygiene`*
- **AC-Q5.3** Given the issue, when closed, then it links the answer on GitHub's queue and ADR 0013 records the choice. *Test: manual (checked at close)*

## Design (own queue)

### (a) Order: first in, first out

- New board number field `Queue`, created by the script if missing. It is not a rank the owner types: it is the order PRs were queued. A PR is queued by `python scripts/merge_queue.py --enqueue <pr>` (the agent's last step) or, if the agent forgot, by the next run (PR number order).
- Eligible means: PR not a draft, it closes issue #n, the card of #n is In Development, no `needs-fix` label. Gate 1 stays the owner's move.

### (b) One run

`python scripts/merge_queue.py [--dry-run | --enqueue <pr> | --needs-fix]`

1. Read PRs (`gh pr list --json number,isDraft,body,labels,title,mergeStateStatus,statusCheckRollup`) and the board items. Give a number to every eligible PR that has none. Order by number.
2. Take the first PR and look at it:
   - conflict (`DIRTY`) or red checks: hand it back (see c) and take the next PR.
   - `BEHIND`: `gh pr update-branch <n>` (merges `main` in, no force push), then end the run. If this fails on a conflict: hand back, next PR.
   - checks pending, none yet, or any state we do not know: end the run (wait). Never skip ahead past a waiting PR.
   - `CLEAN` and green: `gh pr merge <n> --squash`, then `python scripts/sync_board.py`, then end the run.
3. One merge per run: a merge changes `main`, so everything is re-read next time.
4. At the end, print `fix: #n cause` for every `needs-fix` PR.

Two PRs editing the changelog: PR1 merges; PR2 is `BEHIND`; the queue updates it; if both added lines in the same spot, the update conflicts and PR2 gets `needs-fix`. That is the one case work comes back, by design.

### (c) Hand-back and the fix step

- The queue adds the label `needs-fix` (created if missing) and one comment starting `<!-- merge-queue -->`: `The queue could not merge this PR: <conflict in files | red checks>. Fix it on top of main, push, then run python scripts/merge_queue.py --enqueue <n>.`
- At the end of a batch the board skill runs `python scripts/merge_queue.py --needs-fix` and starts one sub-agent per number, in its own worktree: merge `main`, fix, run tests, push, `--enqueue`. The queue then retries it, at the end of the line.
- The queue never resolves, rebases or force pushes. It only calls `update-branch`, `merge --squash` and label and comment calls.
- Safe defaults: no token, a failed `gh` call or an unreadable state means do nothing and exit 1 with one line. A hand-merged PR is fine: the next run re-reads.
- Red checks block nothing on an unprotected `main`, so the queue is the guard: it merges only a clean state with all checks green.

### (d) Where it runs

- `.github/workflows/merge-queue.yml`: `workflow_run` of CI (completed), `schedule` every 15 minutes, `workflow_dispatch`; `concurrency: merge-queue` with `cancel-in-progress: false`; `BOARD_TOKEN` (the default token starts no CI run after `update-branch`).
- The `board` skill runs the same script by hand. A hook was rejected: it runs on one machine and only while an agent is alive, which is the waiting we remove.

### (e) Agent definition of done

Green PR, ready for review, card in In Development, queued: stop. The agent may keep watching but need not. Written once in the constitution; `board` and `close` point to the queue.

## Mock

```
$ python scripts/merge_queue.py
queue: #71 gets Queue 1, #72 gets Queue 2
queue: #71 green and up to date, squash-merged
sync: #70: In Development -> Acceptance
...next run, #72 is behind: branch updated, wait for CI...
queue: #72 green and up to date, squash-merged
```

```
queue: #73 conflict in CHANGELOG.md, labelled needs-fix
queue: #74 green and up to date, squash-merged
fix: #73 conflict in CHANGELOG.md
```

## Tasks

- [x] Tests first: `test_merge_queue`, `test_merge_queue_workflow`, wording cases in `test_repo_hygiene`
- [x] `scripts/merge_queue.py` and `.github/workflows/merge-queue.yml`
- [x] Constitution (trimmed to 900 words), skills `board` and `close`
- [x] ADR 0013, `VERSION`, `CHANGELOG.md`
