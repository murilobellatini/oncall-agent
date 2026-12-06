---
name: close
type: Skill
description: Land a pull request and close its issue: merge on green, tick the checks, link the PR, the card moves to Acceptance after the merge, clean up branch and worktree. Use when a PR is ready to merge, after it merged, or when an issue is done or dropped.
---
# close: land the PR, close the issue, move the card

Nothing is left half-open. Rules: `CONSTITUTION.md` (Work flow, Close only via Acceptance). Write every comment with `write-short`.

Comment on every move: every close and every move to Acceptance or Spec Review leaves a short comment (what was done, PR link, what the owner does next); `CONSTITUTION.md` (Close only via Acceptance) says every close has a reason comment. `sync_board.py` posts a standard one if you did not, and `gates.py close` flags a card without one.

## Steps
1. **Queue.** Run `gh pr checks <n> --watch` until green, then `python scripts/board/merge_queue.py --enqueue <n>` and stop: the merge queue squash-merges in order (you may wait, you need not). Never run `gh pr merge` yourself.
2. **Tick.** Before Acceptance, run every item in `Check before closing` that a command can verify. Tick it `[x]` in the issue body with evidence in a few words, e.g. `(Checked: 4 branches deleted)`. Link the merged PR inside the issue text. Leave only what needs the owner's eyes unticked and end those with a clickable link to exactly what to check and then `(owner)` (`scripts/checks/gates.py open` fails any other open item); `scripts/checks/gates.py close` lists what is left.
3. **Comment.** The PR says `Closes #n`; if the issue is still open, close it. Add one short comment: what was done, with PR, PRD, release and docs linked inside the text (run `scripts/checks/check_links.py` first). Copy the checks list and end with two lines: `To move to Done:` what the owner checks, and `To push back:` move the card to In Development and comment a few remarks.
4. **Move.** Commands: `gh project item-edit` (ids from `gh project field-list 1 --owner murilobellatini --format json`).
   - Merged: **Acceptance**, via `python scripts/board/sync_board.py`.
   - Dropped or merged into another issue: comment the reason first (never close without one), `gh issue close --reason "not planned"` (or `duplicate`), then move the card to **Acceptance**; the owner moves it to **Done**.
   - Stuck: keep the column, fill `Waiting on`.
5. **Tag.** Automatic (constitution, Tags). If `VERSION` changed, check `gh release list` shows it.
6. **Clean up.** `git worktree remove`, then `git worktree prune`. Then `git pull` in main: GitHub deleted the remote branch and `post-merge` deletes the local one. Check with `scripts/board/clean_branches.sh --dry-run`.
7. **Report** in one line with the links.

## Pushback
Open a follow-up PR (`Closes #n` or `Refs #n`) in a new worktree. Never reopen the merged PR.
