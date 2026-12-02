---
name: board
type: Skill
description: Run the work board: read what the owner put in Go, build it, open the PR, merge green PRs, tag releases and keep every card, link and field up to date. Use at session start, after merging, or when the owner says board, backlog or priorities.
---
# Board

The project board "On-call agent: work board" (`gh project view 1 --owner murilobellatini`) says what to build and in which order. Rules: `CONSTITUTION.md` (Work flow).

## Columns

- **Backlog**: ideas and asks, not started.
- **Blocked (unblock me)**: waits on something; `Waiting on` says what.
- **Go (Claude works)**: approved. Build it, highest `Priority` first.
- **Review (you check)**: its PR is merged; the owner reviews main.
- **Done**: the owner accepted it.

## Fields

- `Priority`: 1 Critical, 2 High, 3 Medium, 4 Low.
- `Package`: Interview Dec 7, Delivery, Open source, Future ideas.
- `PRD`: link to the PRD in `specs/releases/`, set when the card moves to Go.
- `Waiting on`: only for Blocked cards.

## Routine

1. **Sync.** At session start, after every merge and every ~30 minutes in a long session (`/loop 30m`), run `python scripts/sync_board.py`.
2. **List.** `gh project item-list 1 --owner murilobellatini --format json`. Work only on Go cards, by `Priority`.
3. **Build.** One sub-agent and one worktree per card. Write the PRD and SPEC items (skill `spec`), build (skill `deliver`), open a PR with `Closes #n`, fill the `PRD` field.
4. **Merge.** A background sub-agent watches CI and merges when green: skill `close`. Never force push; if behind, merge `main` into the branch.
5. **Tag.** After a merge that bumps `VERSION`, tag `vX.Y.Z` on the merge commit and push the tag.
6. **Move cards** with `gh project item-edit`. Write every issue body and comment with `write-short`, with working links.
7. **New ask:** skill `issue`. **Pushback:** a follow-up PR on the same issue (see `close`).
