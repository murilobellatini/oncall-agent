---
name: issue
type: Skill
description: Create a backlog issue the right way: short title, template body, on the board with Status, Priority and Package set, and Waiting on if blocked. Use for every new ask from the owner, before anything else.
---
# issue: one ask, one complete card

Every ask becomes an issue on the board "On-call agent: work board". A card is never left without a Priority and a Package.

## Status, in step with GitHub
| Board | GitHub issue status |
|---|---|
| Backlog, Blocked | Backlog |
| Go | Todo, then In progress when work starts (PR open or not yet merged) |
| Review | In review (PR merged) |
| Done | closed as Done |
| Dropped | closed as Not planned or Duplicate |

## Steps
1. **Title and body.** Copy the shape of the example in `write-short`: lead paragraph, `**Requirements**` (few one-line bullets), `**Check before closing**` (the smallest list of checks; the agent auto-checks and ticks what it can, see `close`), PRD line. Write them with the skill `write-short`: title under 6 words, a short lead paragraph (what and why), then bullets only if needed (done when). Use the `backlog-request` template.
2. **Priority** (required): 1 Critical, 2 High, 3 Medium, 4 Low. Infer it from the ask, the deadline (Interview Dec 7) and the other cards. Unsure? Ask the owner in one line.
3. **Package** (required): Interview Dec 7, Delivery, Open source or Future ideas. Same rule: infer, else ask.
4. **Status.** Always Backlog (or Blocked if it waits on something). Never Go: only the owner moves a card to Go, and nothing is built before that.
5. **Waiting on** (required when Blocked): who or what unblocks it, in a few words. No Blocked card without it.
6. **Create and fill.**
   - `gh issue create --title ... --body ...`
   - `gh project item-add 1 --owner murilobellatini --url <issue url> --format json`
   - `gh project item-edit` for Status, Priority, Package (and Waiting on). Field and option ids: `gh project field-list 1 --owner murilobellatini --format json`.
7. **Links and PRD.** Links sit inside the body text (PRD, spec, docs, related issues, PR). Every issue names its PRD (`specs/releases/PRD-vX.Y.Z.md`), or says "No PRD: <why>" for tooling. Set the `PRD` field when a PRD exists. Check links with `scripts/check_links.py` before creating. Add new links as soon as they exist.
8. **Close.** Use the skill `close`. Review means the PR is merged; the owner pushes back by moving the card to Go with remarks.
9. **Check.** Read the card back; Priority, Package and Status are set. Report the link in one line.
