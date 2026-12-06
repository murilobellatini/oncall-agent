---
type: Guide
title: The nightly run
description: When the live model runs, who triggers it, what happens when it fails and who reacts.
---
# The nightly run

The real model runs only here, never on a push, in pre-push or in the CI of a pull request ([workflow](https://github.com/murilobellatini/oncall-agent/blob/main/.github/workflows/nightly-run.yml)). Everything else runs offline with the scripted model, at no cost.

**When.** Every night at 03:14 UTC (one live run per night, cents of model cost), until the owner turns it off after the interview (Dec 7). By hand any time to check all is good: Actions tab, "Nightly", Run workflow, or `gh workflow run nightly-run.yml`. To turn it off, delete the two lines `schedule:` and `  - cron: "14 3 * * *"` under `on:` in the workflow, or disable the workflow in the Actions tab.

**What runs.** Only the `clean` scenario: first the scripted run, then, only if that passed, the real model. Other scenarios are skipped until the owner adds them to `SCENARIOS` in the workflow.

**If it fails** (schedule or by hand, same rule). [nightly_issue.py](https://github.com/murilobellatini/oncall-agent/blob/main/scripts/ci/nightly_issue.py) opens one issue "Nightly run failed", Critical, in In Development, with the run link and a one-shot command to reproduce. A second failure adds a comment to it, never a new issue.

**Who reacts.** The agent working on the board fixes it first, before any other card (skill [board](https://github.com/murilobellatini/oncall-agent/blob/main/.claude/skills/board/SKILL.md), step 0). The owner checks the next run is green.

**Re-run by hand.** `gh workflow run nightly-run.yml`, then look at [the runs](https://github.com/murilobellatini/oncall-agent/actions/workflows/nightly-run.yml).
