---
type: Template
title: Pull request template
description: Checklist every pull request completes before review.
---

## Checklist

Short lead paragraph: what changed and why. Same shape as issues (skill `write-short`).

**Requirements**
- One-line bullets, links inside the text.

**Check before merging**
- [ ] The smallest list of manual checks for the owner, each a clickable link to what to check, then `(owner)`. Tick what you verified.

No PRD: <why>, or the PRD link. Closes #<issue>

- [ ] Spec AC ids named
- [ ] Test names listed for each AC
- [ ] PRD for this release exists
- [ ] Traceability report refreshed
- [ ] Changelog and version bumped
- [ ] No secrets in the diff
