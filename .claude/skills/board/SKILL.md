---
name: board
type: Skill
description: Run the work board: read what the owner put in Go, build it, open the PR, merge green PRs, tag releases and keep every card, link and field up to date. Use at session start, after merging, or when the owner says board, backlog or priorities.
---
# Board

The project board "On-call agent: work board" (`gh project view 1 --owner murilobellatini`) is the source of truth for what to build and in which order. See `CONSTITUTION.md` (Backlog first).

## Columns

- **Backlog**: ideas and asks, not started.
- **Blocked (unblock me)**: waiting on something. The `Waiting on` field says what.
- **Go (Claude works)**: the owner approved it. Build it now, highest `Priority` first.
- **Review (you check)**: its pull request (`Closes #n`) is merged, so the owner reviews what is on main.
- **Done**: the owner accepted it.

## Fields

- `Priority`: 1 Critical, 2 High, 3 Medium, 4 Low. The owner changes it.
- `Package`: Interview Dec 7, Delivery, Open source, Future ideas (one colour each).
- `PRD`: link to the PRD in `specs/releases/`. Written when the card moves to Go.
- `Waiting on`: only for Blocked cards.

## Routine

0. **Only the owner moves a card to Go.** Never do it yourself. Cards outside Go get issues, PRDs, specs and mocks, never code.
0. **Sync.** At session start, after every merge and every ~30 minutes in a long session (`/loop 30m`), run `python scripts/sync_board.py`. It moves Go cards with a merged PR to Review (open PRs stay in Go), and closes issues the owner moved to Done. Only the owner moves cards to Go and to Done.
1. List the board: `gh project item-list 1 --owner murilobellatini --format json`. Work only on cards in Go, by `Priority`.
2. Build each Go card in its own worktree (`git worktree add ~/worktrees/<topic> -b feat/<topic>`), one sub-agent per card, so cards run in parallel and in isolation. For a card: write its PRD and SPEC items first (skill `spec`), then build (skill `deliver`), open a PR with `Closes #n`, fill the `PRD` field. The card stays in Go until the PR is merged; then it moves to Review (skill `close`).
3. Do not wait on CI yourself: start a background sub-agent to watch the PR and merge it automatically when green, without asking, if its card is in Go. Merge only green PRs: `gh pr merge N --squash --delete-branch`. Never force push. If a branch is behind, merge `main` into it.
4. After every merge, delete the branch (`git push origin --delete <branch>`, `git branch -d <branch>`) and remove the worktree (`git worktree remove ~/worktrees/<topic>`, then `git worktree prune`).
5. After a merge that bumps `VERSION`: tag `vX.Y.Z` on the merge commit and push the tag. The release workflow publishes the release.
6. Move cards (`gh project item-edit`). Every issue body, comment and closing comment follows the skill `write-short`, with working links inside the text (PRD, spec, docs, PR). Landing a PR and moving its card: skill `close`.
7. Pushback: the owner moves a Review card back to Go with remarks in a comment. Open a new follow-up PR that links the same issue.
8. New ask from the owner: use the skill `issue` (Priority and Package always, Waiting on if Blocked).
