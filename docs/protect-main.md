---
type: Guide
title: Protect main
description: The exact ruleset for main, why it is not applied by an agent, and the one command that applies it.
---
# Protect main

The repo is public, so a ruleset is free. [`.github/main-ruleset.json`](https://github.com/murilobellatini/oncall-agent/blob/main/.github/main-ruleset.json) says what it enforces; the owner applies it once, because a wrong setting could lock out our own [merge queue](adr/0013-own-merge-queue-not-githubs.md).

**What it enforces on main**
- A pull request is required, squash only: no direct push.
- No force push, no branch deletion.
- The one required check is `ci`.
- Only the repository admin (the owner token behind `BOARD_TOKEN`) may bypass, and only through a pull request.

**Why an agent did not apply it:** the queue runs as the last step of `ci`, so `ci` is still pending when it merges. Without the admin bypass GitHub reports the PR as blocked; the bypass should allow it, but only a real merge proves it. The ruleset `main` that exists today is disabled and has no bypass, so it stays off.

**Apply**

```
gh api repos/murilobellatini/oncall-agent/rulesets/28754852 -X PUT --input .github/main-ruleset.json
```

**Undo at once if the queue stops merging**

```
gh api repos/murilobellatini/oncall-agent/rulesets/28754852 -X PUT -f enforcement=disabled
```

**Check (owner):** apply, push a green PR, see the queue merge it, then try `git push origin main` and see it refused. Rules: [github.com/murilobellatini/oncall-agent/rules](https://github.com/murilobellatini/oncall-agent/rules) (owner)
