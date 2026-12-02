---
name: issue
type: Skill
description: Create a backlog issue the right way: short title, template body, on the board with Status, Priority and Package set, and Waiting on if blocked. Use for every new ask from the owner, before anything else.
---
# issue: one ask, one complete card

Every ask becomes an issue on the board "On-call agent: work board". A card is never left without a Priority and a Package.

## Steps
1. **Title and body.** Write them with the skill `write-short`: title under 6 words, a short lead paragraph (what and why), then bullets only if needed (done when). Use the `backlog-request` template.
2. **Priority** (required): 1 Critical, 2 High, 3 Medium, 4 Low. Infer it from the ask, the deadline (Interview Dec 7) and the other cards. Unsure? Ask the owner in one line.
3. **Package** (required): Interview Dec 7, Delivery, Open source or Future ideas. Same rule: infer, else ask.
4. **Status.** Backlog by default. Go only if the owner said to build it now. Blocked if it waits on something.
5. **Waiting on** (required when Blocked): who or what unblocks it, in a few words. No Blocked card without it.
6. **Create and fill.**
   - `gh issue create --title ... --body ...`
   - `gh project item-add 1 --owner murilobellatini --url <issue url> --format json`
   - `gh project item-edit` for Status, Priority, Package (and Waiting on). Field and option ids: `gh project field-list 1 --owner murilobellatini --format json`.
7. **Links.** The body ends with `## Links`: PRD, spec, docs, related issues, PR. Add each new link as soon as it exists (comment or body).
8. **Close.** Close with one short comment (skill `write-short`): what was done, plus links to the PR, release and docs. No close without links.
9. **Check.** Read the card back; Priority, Package and Status are set. Report the link in one line.
