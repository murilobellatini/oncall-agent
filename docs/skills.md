---
type: Index
title: Skills
---
![skills](assets/banners/skills.svg)

![flow](assets/diagrams/skills-flow.svg)

# Skills

Plain-markdown work-process skills any AI coding tool can follow. Each is one folder with a `SKILL.md`, sparse and under 60 lines. The usual flow is spec, mock, decide, deliver, with hooks as the gate and visual-docs for diagrams.

| Skill | When to use it | Folder |
|---|---|---|
| board | Run the work board: build what the owner moved to In Development, open PRs, merge green ones, keep cards current | [.claude/skills/board](../.claude/skills/board/SKILL.md) |
| spec | Before building: PRD, mock, acceptance criteria, test strategy | [.claude/skills/spec](../.claude/skills/spec/SKILL.md) |
| mock | Show the result (output, screenshots, clickable HTML) before any code | [.claude/skills/mock](../.claude/skills/mock/SKILL.md) |
| decide | The owner faces a choice: options, recommendation, trade-offs; then an ADR in `docs/adr/` | [.claude/skills/decide](../.claude/skills/decide/SKILL.md) |
| deliver | After approval: small releases, tests, tags, status updates | [.claude/skills/deliver](../.claude/skills/deliver/SKILL.md) |
| issue | Every new ask: issue on the board with Priority, Package, Waiting on if stuck | [.claude/skills/issue](../.claude/skills/issue/SKILL.md) |
| pick-model | Before specifying or building an issue: the cheapest model that does it well, and a double check; sets the card fields `Spec model`, `Build model` with `scripts/board/set_models.py` | [.claude/skills/pick-model](../.claude/skills/pick-model/SKILL.md) |
| bundle-release | Many cards at once: one compatible release, strict merge order, night retries | [.claude/skills/bundle-release](../.claude/skills/bundle-release/SKILL.md) |
| issue-update | Scope, mock, spec or PR changed: update the body and comment what to review | [.claude/skills/issue-update](../.claude/skills/issue-update/SKILL.md) |
| write-short | Any issue, PR, doc or reply: lead paragraph, bullets only if needed, as short as possible | [.claude/skills/write-short](../.claude/skills/write-short/SKILL.md) |
| close | Land a PR: merge on green, close the issue with links, move the card, clean up | [.claude/skills/close](../.claude/skills/close/SKILL.md) |
| hooks | Install or debug the pre-push test gate | [.claude/skills/hooks](../.claude/skills/hooks/SKILL.md) |
| visual-docs | Banners and diagrams for repo docs | [.claude/skills/visual-docs](../.claude/skills/visual-docs/SKILL.md) |
