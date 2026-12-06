---
name: board
type: Skill
description: Run the work board: build what the owner moved to In Development, open the PR, merge green PRs and keep every card, link and field up to date. Use at session start, after merging, or when the owner says board, backlog or priorities.
---
# Board

The project board "OnCall Agent Delivery Tracker" (`gh project view 1 --owner murilobellatini`) says what to build and in which order. Rules: `CONSTITUTION.md` (Work flow).

## Columns

Names, owners and gates: `CONSTITUTION.md` (Work flow). Yours to act on:

- **Specification**: draft the PRD and SPEC pair in a draft PR (`Closes #n`, the build gate skips drafts), then move the card to Spec Review.
- **In Development**: build it, highest `Priority` first; after the merge it moves to Acceptance.

## Fields

- `Priority`: 1 Critical, 2 High, 3 Medium, 4 Low.
- `Package`: Interview Dec 7, Delivery, Open source, Future ideas.
- `PRD`: link to the PRD in `specs/releases/`, set when the PRD is written.
- `Spec model`, `Build model`: Haiku, Sonnet or Opus, from skill `pick-model`; `python scripts/board/set_models.py` fills them from the `Models:` line of each issue.
- `Waiting on`: why a stuck card waits, whatever its column.

## Routine

Comment on every move: a move to Acceptance or Spec Review (and every close) needs a short comment after the move: what was done, PR link, what the owner does next (`CONSTITUTION.md`, Close only via Acceptance). `sync_board.py` posts it for Acceptance; for Spec Review you post it.

0. **Critical incidents first.** List open issues opened by CI with `Priority` Critical (for example "Nightly run failed", see `docs/nightly.md`) and fix them before any other card, whoever is working. A repeat failure is a comment on the open issue, never a second one.
1. **Sync.** At session start, after every merge and every ~30 minutes in a long session (`/loop 30m`), run `python scripts/board/sync_board.py`. Then run `python scripts/checks/gates.py close`: it lists closed issues outside Acceptance, closes without a reason and unticked checks.
2. **List.** `gh project item-list 1 --owner murilobellatini --format json`. Work only on cards in Specification or In Development, by `Priority`.
3. **Build.** One sub-agent and one worktree per card, started with the card's `Build model` as the `model` parameter (`Spec model` for the spec); an Opus agent gets at most 3 loops (`pick-model`). Write the PRD and SPEC items (skill `spec`), build (skill `deliver`), open a PR with `Closes #n`, fill the `PRD` field.
4. **Queue.** A green PR is queued (`merge_queue.py --enqueue <n>`, skill `close`) and the agent stops; the merge queue (workflow `merge-queue.yml`, or run `python scripts/board/merge_queue.py`) merges one at a time. Never force push. At the end of a batch run `python scripts/board/merge_queue.py --needs-fix`: start one background sub-agent per PR labelled `needs-fix`, in its own worktree, to merge `main`, fix, run the tests, push and `--enqueue` again; the queue retries it.
5. **Tag.** Automatic (constitution, Tags). Check `gh release list` shows the new version.
6. **Move cards** with `gh project item-edit`. Write every issue body and comment with `write-short`, with working links.
7. **New ask:** skill `issue`. **Pushback:** a follow-up PR on the same issue (see `close`).
