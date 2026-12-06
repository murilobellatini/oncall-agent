---
name: spec
type: Skill
description: Turn an idea into a validated spec in one go: PRD, mock for the owner to approve, acceptance criteria and test strategy. Use before building any feature or release, for any AI tool that reads AGENTS.md.
---
# spec: from idea to approved spec

The owner decides, the AI drafts. Nothing is built until the owner approves the mock and the acceptance criteria. Keep every artifact sparse: one leading paragraph, bullets only when needed.

## Steps
0. **Backlog first.** The request must be a GitHub issue labelled `ready` (new requests start as `proposed`; the owner promotes them). If there is none, open one with `gh issue create --label proposed` and stop. Move it to `doing` when you start.
1. **Check what exists.** Search the repo and the market first (`docs/interview/market-benchmark.md`). Say what you will reuse.
2. **PRD (half a page).** Who benefits, the problem, the goal as a number, non-goals. Save as `specs/releases/PRD-vX.Y.Z.md` from `specs/TEMPLATE-PRD.md`.
3. **Mock before code.** Use the `mock` skill: sample output or report for a CLI/agent change, screenshots or one clickable HTML file for a complex flow. Put it in the SPEC, section Mock. Look at it yourself before sending (no overlap, no cut-off). Hard choices go through the `decide` skill.
4. **Acceptance criteria.** Given/When/Then, each naming the test that proves it. Write one `specs/releases/SPEC-vX.Y.Z.md` (template `TEMPLATE-SPEC.md`) with the same issue and version as the PRD, and list the tasks in both. Keep the pair in a draft PR; the check `scripts/checks/check_spec_pair.py` must pass.
5. **Test strategy.** Per story: unit, scenario (scripted LLM) or real-model smoke. Never spend money in tests. Name edge cases and failure paths.
6. **Self-check.** Does every source requirement map to a story? Does any story break the `CONSTITUTION.md`? Is anything out of scope hiding in a story?
7. **Ask once.** Send the mock plus the AC list and ask "go, change, or drop?". Each reply is one new round (`mock2`, `mock3`) with three bullets on what changed; keep what the owner liked. Plan small releases, each testable on its own. On "go", hand over to the `deliver` skill. Never write code before the go.

## Output
- `specs/releases/PRD-vX.Y.Z.md` (PRD and tasks)
- `specs/releases/SPEC-vX.Y.Z.md` (ACs and tasks; `specs/SPEC.md` is only the index)
- an updated `docs/reference/scope-check.md` when a source document exists
