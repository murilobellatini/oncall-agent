---
type: ADR
title: 0014 Incident report journey
---
# 0014 Incident report journey

**Status:** Proposed | **Date:** 2026-12-04 | **Issue:** [#76](https://github.com/murilobellatini/oncall-agent/issues/76)

## Context
The report must read in 10 seconds and meet the home assignment A1 to A9 ([source](../reference/Interview_Assignment.pdf), list in #76). Real on-call products share one pattern: symptom first, visible work, short cited root cause, a human action (button, ticket, PR, approve in chat), no confidence percentage. No standard fixes the layout of a live page. [Landscape and links](landscape-incident-report.md).

## Decision
One journey on every run, same report in the deck: chat message (Slack or Teams) with the next action first, then the report page, then a follow-up GitHub issue for traceability. Links open closed-able info panels with simulated data; all of it is labelled SIMULATED. The clickable mock lives at `docs/site/mocks/journey/`, published by `scripts/ci/publish_pi.sh` under the deck URL, not in Claude.
Severity scale, shown as a word (never a numbered level): Low, a visual issue; Medium, broken with a workaround; High, broken without a workaround; Critical, several things broken without a workaround, or data loss or mismatch. Escalation (a human is paged) is High or Critical.
Report shape, minimal: a top card (status, severity word, root cause, who was paged, what to do now, quick links, next update), then What happened, What the agent did, Why a human is needed, Next steps, and the steps with reasoning collapsed by default. Footer: Simulated environment.
Rejected: static HTML only (no action surface, no traceability); full web app (cost far above a take-home, no gain for the reader).

## Consequences
- Build tasks, one PR each:
  - report: render the chat card, page, panels and issue body from the `IncidentReport` fields only.
  - report: SIMULATED label on every stub value (A8).
  - deck: embed the same rendered report, drop the second copy, and add a slide that explains the journey.
  - `scripts/ci/publish_pi.sh`: copy `docs/site/mocks/journey/`; `scripts/checks/check_links.py` covers it.
  - tests naming A1 to A9.
- Confidence stays in the data but is not the headline.
- The real chat and GitHub calls stay stubs; the mock only shows them.
