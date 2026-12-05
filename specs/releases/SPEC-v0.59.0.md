---
type: Spec
title: SPEC v0.59.0 Protect main
release: v0.59.0
version: 0.59.0
issue: 74
prd: PRD-v0.59.0.md
status: draft
---
# SPEC v0.59.0: Protect main

**Issue:** [#74](https://github.com/murilobellatini/oncall-agent/issues/74) | **Version:** 0.59.0 | **PRD:** [PRD-v0.59.0](PRD-v0.59.0.md)

Recommended model: Sonnet (settings file and docs, tests read them).

## Test strategy

Unit tests read the ruleset file and the guide, no network, no cost: `tests/unit/test_main_ruleset.py`.

## Acceptance criteria

### PM Main ruleset
- **AC-PM1** Given the ruleset, when read, then it targets the default branch, blocks deletion and force push, requires a squash pull request. *Test: `unit/test_main_ruleset`*
- **AC-PM2** Given the ruleset, when read, then the only required check is `ci` and only the admin role may bypass, through a pull request. *Test: `unit/test_main_ruleset`*
- **AC-PM3** Given the guide, when read, then it holds the apply and undo commands, why an agent did not apply it, and an owner check with a link. *Test: `unit/test_main_ruleset`*

## Risk and owner check

- The queue runs inside `ci`, so the required `ci` check is pending while it merges. The ruleset stays disabled until the owner applies it.
- Apply: `gh api repos/murilobellatini/oncall-agent/rulesets/28754852 -X PUT --input .github/main-ruleset.json`
- Undo: `gh api repos/murilobellatini/oncall-agent/rulesets/28754852 -X PUT -f enforcement=disabled`
- Owner check: apply, queue a green PR and see it merge, then try `git push origin main` and see it refused.

## Tasks

- [ ] Tests first
- [ ] Ruleset file and guide
- [ ] `VERSION` 0.59.0, `CHANGELOG.md`, ACs name their tests
