---
name: close
type: Skill
description: Land a pull request and close its issue: merge on green, close with a linked comment, move the board card, clean up branch and worktree. Use when a PR is ready to merge, after it merged, or when an issue is done or dropped.
---
# close: land the PR, close the issue, move the card

Nothing is left half-open. Write every comment with the skill `write-short`.

## Steps
1. **Green first.** Merge only when all checks pass: `gh pr checks <n> --watch`, then `gh pr merge <n> --squash`. Never wait in the main chat: hand the whole skill to a background sub-agent with a self-contained brief (PR, issue, card, what to report). Never merge on red.
2. **Close the issue.** The PR says `Closes #n`, so the merge closes it. If it did not, close it by hand. Add one short comment: what was done, with the PR, PRD, release and docs linked inside the text. Run `scripts/check_links.py` on the comment first.
   - **Owner action (required).** Copy the issue's `Check before closing` list into the comment, then end with two lines: `To move to Done:` the exact thing the owner checks or does (one or two steps, with the link or command), and `To push back:` how to reject it (reopen, comment what is wrong, move the card back to Go).
3. **Auto-check first.** Before moving to Review, run every item in `Check before closing` that a command can verify (branches, files, CI, settings). Tick it `[x]` in the issue body with the evidence in a few words, e.g. `(Checked: 4 branches deleted)`. Leave only the items that need the owner's eyes unticked. Do this whenever progress is made, not only at close.
4. **Move the card.**
   - Merged and waiting for the owner: **Review**, with the owner action in the comment. The owner moves it to Done or pushes back.
   - Accepted by the owner: **Done**.
   - Dropped: comment why, close with `gh issue close --reason "not planned"` (or `duplicate`), move to **Done**. Finished: close as completed.
   - Stuck: **Blocked**, and fill `Waiting on`.
   - Commands: `gh project item-edit` (ids from `gh project field-list 1 --owner murilobellatini --format json`).
5. **Sync.** Run `python scripts/sync_board.py`: it moves the card to Review now, and closes the issue once the owner moves it to Done.
6. **Tag.** If `VERSION` changed, tag `vX.Y.Z` on the merge commit and push the tag.
7. **Clean up.** Remove the worktree (`git worktree remove`, then `git worktree prune`). Then `git pull` in main: GitHub already deleted the remote branch and the `post-merge` hook deletes the local one. Check with `scripts/clean_branches.sh --dry-run`.
8. **Report in one line** with the links.
