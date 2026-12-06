---
type: PRD
title: PRD v0.77.0 Two new skills
release: v0.77.0
version: 0.77.0
issue: 122
spec: SPEC-v0.77.0.md
status: in-progress
backfilled: false
---
# PRD v0.77.0: Two new skills

**Issue:** [#122](https://github.com/murilobellatini/oncall-agent/issues/122) | **Version:** 0.77.0 | **SPEC:** [SPEC-v0.77.0](SPEC-v0.77.0.md)

**Problem:** two finished skills exist only on the unmerged branch `feat/bundle-release`, so agents cannot follow them on main.
**Goal:** both skills on main, indexed, and `issue-update` followed whenever the owner asks to change an existing issue.

## Scope

- Add `.claude/skills/bundle-release/SKILL.md` and `.claude/skills/issue-update/SKILL.md` from branch `feat/bundle-release`.
- One row each in `docs/skills.md`, and both names in the skill list in `AGENTS.md`.
- Skill `issue` points to `issue-update` when the owner asks to change an existing issue.
- A test that every skill folder is indexed.

**Out of scope:** the other edits on `feat/bundle-release` (it reverts path fixes on main), any change to the skills' text, the bundle helper scripts on that branch.

## Tasks

- [x] Tests first (SPEC criteria)
- [x] Copy the two skills from `feat/bundle-release`
- [x] Index rows in `docs/skills.md` and `AGENTS.md`
- [x] Pointer in skill `issue`
- [x] VERSION and CHANGELOG entry

## Spec

Criteria ids in [SPEC-v0.77.0](SPEC-v0.77.0.md) (for example AC-S1.1). Same issue and version as this PRD.

## Acceptance

All criteria in the SPEC pass, and `scripts/dev.sh test` and `scripts/dev.sh check` are green.

## Evidence

Filled at release: tests, CI run, links to the PR and traceability.
