---
name: close
type: Skill
description: Land a pull request and close its issue: merge on green, tick the checks, link the PR, move the card to Review after the merge, clean up branch and worktree. Use when a PR is ready to merge, after it merged, or when an issue is done or dropped.
---
# close: land the PR, close the issue, move the card

Nothing is left half-open. Write every comment with the skill `write-short`.

## Steps
1. **Merge automatically when green.** A card in Go with a green PR is merged without asking: `gh pr checks <n> --watch`, then `gh pr merge <n> --squash`. Never merge on red, never merge a PR whose card is not in Go. Never wait in the main chat: hand the skill to a background sub-agent with a self-contained brief (PR, issue, card, what to report).
2. **Merge before Review.** A card reaches Review only after the merge, never before. Done means checklist ticked, PR merged, PR linked in the issue.
3. **Auto-check and tick.** Run every item in `Check before closing` that a command can verify (branches, files, CI, settings). Tick it `[x]` in the issue body with the evidence in a few words, e.g. `(Checked: 4 branches deleted)`. Link the merged PR inside the issue text. Leave only what needs the owner's eyes unticked.
4. **Comment and move.** The PR says `Closes #n`, so the merge closes the issue; if not, close it by hand. Add one short comment: what was done, with the PR, PRD, release and docs linked inside the text (run `scripts/check_links.py` first). Copy the `Check before closing` list into it and end with two lines: `To move to Done:` the exact thing the owner checks or does, and `To push back:` move the card to Go and comment a few remarks. Then move the card:
   - Merged: **Review**. The owner moves it to Done.
   - Dropped: comment why, close with `gh issue close --reason "not planned"` (or `duplicate`), move to **Done**.
   - Stuck: **Blocked**, and fill `Waiting on`.
   - Commands: `gh project item-edit` (ids from `gh project field-list 1 --owner murilobellatini --format json`). Agents never move a card to Go or Done.
5. **Sync.** Run `python scripts/sync_board.py`: it moves a card to Review once its PR is merged, and closes the issue once the owner moves it to Done.
6. **Tag.** If `VERSION` changed, tag `vX.Y.Z` on the merge commit and push the tag.
7. **Clean up.** Remove the worktree (`git worktree remove`, then `git worktree prune`). Then `git pull` in main: GitHub already deleted the remote branch and the `post-merge` hook deletes the local one. Check with `scripts/clean_branches.sh --dry-run`.
8. **Report in one line** with the links.

## Pushback
The owner moves the card back to Go with a few remarks in a comment. The agent opens a new follow-up PR (`Closes #n` or `Refs #n`, as many as needed) in a new worktree, never reopens the merged one, and merges it when green like any other.
