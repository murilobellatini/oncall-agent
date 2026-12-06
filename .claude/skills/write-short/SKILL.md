---
name: write-short
type: Skill
description: Write issues, pull requests, docs and replies in the owner's style: one short leading paragraph, then bullets only if needed, as short as possible so anyone understands. Use whenever text is written for the owner or for the repo.
---
# write-short: the owner's style

Short, plain, easy to scan. The reader can always ask for more. Issues, pull requests and closing comments all use the same shape (see the example); a PR says `Check before merging` where an issue says `Check before closing`.

## Rules
1. **Lead paragraph.** One to three plain sentences: what and why. No heading above it.
2. **Bullets only if needed.** Each one a short fact or step, no sub-bullets. Checklists (`- [ ]`) for steps to do.
3. **Cut.** No filler, no jargon, no repeated context, no history of how you got there.
4. **Links inside the text.** Issue, PR, PRD, spec, doc, file, run, release: each one a clickable link placed where it is mentioned, not in a separate list. Do this on create, in every comment and in the closing comment. Use full URLs (`https://github.com/murilobellatini/oncall-agent/blob/main/<path>`), and check every link before posting: `python scripts/checks/check_links.py --text "<text>"`. A file that exists only on a branch is linked as `blob/<branch>/<path>` until merged; `blob/main` works only after the merge. CI runs the same check on every PR description.
5. **Owner checks.** Every open item the owner must check ends with a clickable link to exactly what to check (PR, file on main, report or deck URL, run, release) and then `(owner)`, like `- [ ] Read the diagram: [ways-of-working.svg](https://github.com/murilobellatini/oncall-agent/blob/main/docs/assets/diagrams/ways-of-working.svg) (owner)`. No link, no item.
6. **Titles** under 6 words, plain. Commits and PR titles follow `CONSTITUTION.md` (`type(scope): words`, 60 characters).
7. **Replies to the owner.** Bare minimum first, offer more in one line.

## Check before sending
- Does it open with the point?
- Is every relevant thing a working link, inside the text?
- Could a newcomer follow it in 10 seconds?
- Is anything left that nobody would miss? Delete it.

## Example (copy this shape)
Issue #33, title `Owner-controlled backlog flow`:

```
You decide what gets built: nothing is coded until you move a card to In Development. The rules and tooling for that flow are in [PR #34](https://github.com/murilobellatini/oncall-agent/pull/34), unmerged until you say so.

**Requirements**
- Only you move a card into Specification, In Development and Done ([constitution](https://github.com/murilobellatini/oncall-agent/blob/main/CONSTITUTION.md)).
- Every card shows Priority, Package, PRD and Waiting on ([issue skill](https://github.com/murilobellatini/oncall-agent/blob/main/.claude/skills/issue/SKILL.md)).
- Closing tells you how to reach Done ([close skill](https://github.com/murilobellatini/oncall-agent/blob/main/.claude/skills/close/SKILL.md)).

**Check before closing**
- [ ] The rules in [PR #34](https://github.com/murilobellatini/oncall-agent/pull/34) read right.
- [ ] A new issue lands in Backlog with Priority and Package.

No PRD: tooling only.
```

Shape: short lead paragraph, a few one-line requirements, a very small manual checklist for the owner, PRD line last.
