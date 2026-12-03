---
name: mock
type: Skill
description: Show the result before any code: sample output, screenshots or a clickable HTML mock of the user journey, iterated in rounds. Use for every new UI, report, mail or hard feature, before building.
---
# mock: pictures first, code second

Challenge the idea with a mock. It is cheap to change and fast to decide. Nothing is built before the owner says go.

## Steps
1. **Guess, do not interrogate.** Draft a first mock from the request. One round is about a minute of thinking. Write one line first: who uses it and why.
2. **Show it on real screens.** For a UI, take real screenshots of the current app and overlay only the new items in HTML. For a CLI or agent, show real sample output or a sample report. Use 3 or 4 frames side by side, each with a one-line caption.
3. **Complex flow?** (several steps, interaction, animation) Build a clickable mock: one static HTML file, plain JS screens, tap to move between them, no backend, fake data.
4. **Check it yourself.** Render to an image and look at it: fix overlap, cut-off and wrapped text before sending.
5. **Iterate.** Each reply is one new round in a new file (`mock2`, `mock3`). Say in three bullets what changed. Keep what the owner liked.
6. **Decide.** On "go" or "you decide", pick one and hand over to the `deliver` skill, with the approved mock path in the brief.

## Design rules
- Readable at a glance: no button label on two lines.
- Group related controls; one place for switches and numbers per row.
- Reuse existing components before inventing new ones.
- Mind relative paths so images load from the mock folder.

## Output
Put it in the SPEC, section Mock; only big files (PNG, HTML) go to `docs/mocks/<topic>/`. Never build or deploy before the go.
