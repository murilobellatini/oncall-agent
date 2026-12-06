---
name: issue
type: Skill
description: Create a backlog issue the right way: short title, template body, on the board with Status, Priority and Package set, and Waiting on if stuck. Use for every new ask from the owner, before anything else.
---
# issue: one ask, one complete card

Every ask becomes an issue on the board. Rules: `CONSTITUTION.md` (Work flow). A card is never left without a Priority, a Package and both model fields.

## Status, in step with GitHub
| Board | GitHub issue status |
|---|---|
| Backlog | Backlog |
| Specification, In Development | In progress |
| Spec Review, Acceptance | In review |
| Done | closed as Done |
| Dropped | closed as Not planned or Duplicate |

Browser tests run only after the merge (a push to `main`); a red `main` run opens a backlog card by itself (`scripts/ci/main_failure.py`).

## Steps
1. **Title and body.** Use the `backlog-request` template and the shape of the example in `write-short`: title under 6 words, lead paragraph, `**Requirements**`, `**Check before closing**` (smallest list; `close` ticks what it can; an open item is a clickable link to what to check, then `(owner)` (see `write-short`), else `scripts/checks/gates.py open` fails), PRD line.
2. **Priority** (required): 1 Critical, 2 High, 3 Medium, 4 Low. Infer it from the ask, the deadline (Interview Dec 7) and other cards. Unsure? Ask in one line.
3. **Package** (required): Interview Dec 7, Delivery, Open source or Future ideas. Infer, else ask.
4. **Status.** Always Backlog; the owner moves it on.
5. **Models** (required): run skill `pick-model`, write the line `Models: spec X, build Y` (Haiku, Sonnet, Opus) at the end of the body, then set the fields `Spec model` and `Build model` (`python scripts/board/set_models.py` reads the line and sets both).
6. **Waiting on** (required when it waits on something): who or what unblocks it, in a few words.
7. **Create and fill.**
   - `gh issue create --title ... --body ...`
   - `gh project item-add 1 --owner murilobellatini --url <issue url> --format json`
   - `gh project item-edit` for Status, Priority, Package, Waiting on. Ids: `gh project field-list 1 --owner murilobellatini --format json`.
8. **Links and PRD.** Links sit inside the body text. Name the PRD (`specs/releases/PRD-vX.Y.Z.md`) or write "No PRD: <why>". Set the `PRD` field when one exists. Run `scripts/checks/check_links.py` before creating.
9. **Check.** Read the card back; Priority, Package, Status and both model fields are set. Report the link in one line.
10. **Existing issue.** When the owner asks to change an existing issue, follow skill `issue-update` in the same turn.
