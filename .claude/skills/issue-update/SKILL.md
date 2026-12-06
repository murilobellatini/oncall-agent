---
name: issue-update
type: Skill
description: Keep an issue current: when its scope grows, a mock, spec or PR appears, or the owner decides something, update the body and add a short comment saying what changed and what to review. Use whenever work on a card changes what the issue says.
---
# issue-update: the issue always tells the truth

An issue is the first place the owner looks. If the work moved, the issue moves with it, in the same turn.

## When
- The scope grows or shrinks, or the owner decides something that changes it.
- A mock, a spec PR, a build PR or a published page exists (link it).
- A card now waits on, or blocks, another card.
- Models, version or effort change.

## Steps
1. **Body.** Edit it so it is correct now (skill `write-short`): requirements, the links (spec PR, mock, published page, blocking cards) inside the text, `Models:` line, `Waiting on` field if it waits. Run `scripts/checks/check_links.py` before saving. A file only on a branch is linked as `blob/<branch>/...`.
2. **Comment.** One short comment, newest first, in three parts: `Updated:` what changed and why; `To review:` what the owner should look at, with links; `Next:` who does what. Comment even when the body was fixed, because the body does not notify.
3. **Related cards.** If the change touches another card, update it the same way and link both.
4. **Say it.** One line to the owner: which issues changed.

## Never
Change scope without a comment. Leave a mock or spec only in chat. Copy long text into the comment; link it.
