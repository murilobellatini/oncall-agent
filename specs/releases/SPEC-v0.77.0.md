---
type: Spec
title: Spec v0.77.0 Two new skills
release: v0.77.0
version: 0.77.0
issue: 122
prd: PRD-v0.77.0.md
status: in-progress
---
# SPEC v0.77.0: Two new skills

**Issue:** [#122](https://github.com/murilobellatini/oncall-agent/issues/122) | **Version:** 0.77.0 | **PRD:** [PRD-v0.77.0](PRD-v0.77.0.md)

Copy two finished skills to main, index them, and make the `issue` skill hand over to `issue-update`. Version 0.77.0 assumes #145 takes the release before it; renumber at rebase.

## Test strategy

One new unit file `tests/unit/test_skill_index.py` reads the repo files (no network, no LLM). It checks front matter, the index rows and the AGENTS list, and that the `issue` skill names `issue-update`.

## Acceptance criteria

### S1 Skills exist
- **AC-S1.1** Given `.claude/skills/bundle-release/SKILL.md` and `.claude/skills/issue-update/SKILL.md`, when read, then each starts with front matter whose `name` equals its folder, `type` is `Skill`, and `description` is not empty. *Test: `unit/test_skill_index`*
- **AC-S1.2** Given `docs/skills.md`, when read, then it has one row each for `bundle-release` and `issue-update`, linking to their `SKILL.md`. *Test: `unit/test_skill_index`*
- **AC-S1.3** Given `AGENTS.md`, when read, then its skill list names `bundle-release` and `issue-update`. *Test: `unit/test_skill_index`*
- **AC-S1.4** Given every folder in `.claude/skills/`, when checked, then each one is named in `docs/skills.md` and in `AGENTS.md`. *Test: `unit/test_skill_index`*

### S2 issue-update is enforced
- **AC-S2.1** Given `.claude/skills/issue/SKILL.md`, when read, then it says that when the owner asks to change an existing issue, the agent follows skill `issue-update` in the same turn. *Test: `unit/test_skill_index`*
- **AC-S2.2** Given `.claude/skills/issue-update/SKILL.md`, when read, then it names the body, the comment with `Updated:`, `To review:` and `Next:`, and the one-line owner message. *Test: `unit/test_skill_index`*

## Tasks

- [x] Test first: `tests/unit/test_skill_index.py` fails on main
- [x] Copy both SKILL.md files from `feat/bundle-release`
- [x] Two rows in `docs/skills.md`, two names in `AGENTS.md`
- [x] One pointer line in `.claude/skills/issue/SKILL.md`
- [x] VERSION `0.77.0`, CHANGELOG entry
