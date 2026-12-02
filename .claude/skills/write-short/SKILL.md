---
name: write-short
type: Skill
description: Write issues, pull requests, docs and replies in the owner's style: one short leading paragraph, then bullets only if needed, as short as possible so anyone understands. Use whenever text is written for the owner or for the repo.
---
# write-short: the owner's style

Short, plain, easy to scan. The reader can always ask for more.

## Rules
1. **Lead paragraph.** One to three plain sentences: what and why. No heading above it.
2. **Bullets only if needed.** Each one a short fact or step, no sub-bullets. Checklists (`- [ ]`) for steps to do.
3. **Cut.** No filler, no jargon, no repeated context, no history of how you got there.
4. **Links inside the text.** Issue, PR, PRD, spec, doc, file, run, release: each one a clickable link placed where it is mentioned, not in a separate list. Do this on create, in every comment and in the closing comment. Use full URLs (`https://github.com/murilobellatini/oncall-agent/blob/main/<path>`), and open each new link once to check it works.
5. **Titles** under 6 words, plain. Commits and PR titles follow `CONSTITUTION.md` (`type(scope): words`, 60 characters).
6. **Replies to the owner.** Bare minimum first, offer more in one line.

## Check before sending
- Does it open with the point?
- Is every relevant thing a working link, inside the text?
- Could a newcomer follow it in 10 seconds?
- Is anything left that nobody would miss? Delete it.
