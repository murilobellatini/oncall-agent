---
name: spec
type: Skill
description: Turn an idea into a validated spec in one go: PRD, mock for the owner to approve, acceptance criteria and test strategy. Use before building any feature or release, for any AI tool that reads AGENTS.md.
---
# spec: from idea to approved spec

The owner decides, the AI drafts. Nothing is built until the owner approves the mock and the acceptance criteria. Keep every artifact sparse: one leading paragraph, bullets only when needed.

## Steps
1. **Check what exists.** Search the repo and the market first (`docs/market-benchmark.md`). Say what you will reuse.
2. **PRD (half a page).** Who benefits, the problem, the goal as a number, non-goals. Save as `specs/EPIC-NNN-name.md` from `specs/TEMPLATE-EPIC.md`.
3. **Mock before code.** Use the `mock` skill: sample output or report for a CLI/agent change, screenshots or one clickable HTML file for a complex flow. Save in `specs/mocks/EPIC-NNN/`. Look at it yourself before sending (no overlap, no cut-off). Hard choices go through the `decide` skill.
4. **Acceptance criteria.** Given/When/Then, each naming the test that proves it.
5. **Test strategy.** Per story: unit, scenario (scripted LLM) or real-model smoke. Never spend money in tests. Name edge cases and failure paths.
6. **Self-check.** Does every source requirement map to a story? Does any story break the `CONSTITUTION.md`? Is anything out of scope hiding in a story?
7. **Ask once.** Send the mock plus the AC list and ask "go, change, or drop?". Each reply is one new round (`mock2`, `mock3`) with three bullets on what changed; keep what the owner liked. Plan small releases, each testable on its own. On "go", hand over to the `deliver` skill. Never write code before the go.

## Output
- `specs/EPIC-NNN-*.md` (PRD, stories, ACs, traceability)
- `specs/mocks/EPIC-NNN/` (mock files)
- an updated `docs/reference/scope-check.md` when a source document exists
