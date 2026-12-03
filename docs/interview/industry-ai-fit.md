---
type: Analysis
title: Fit with the role (Industry AI)
description: How this repo maps to the posting. Facts from the posting only; nothing assumed about SAP internals.
---
![fit](../assets/banners/fit.svg)

This repo maps to the posting item by item. Role: AI Engineer – Development Expert, Industry AI (the posting names energy and utilities as the team's domain). Source: `docs/reference/job-posting.md`.

Seven asks of the posting and where each is shown:

| The posting asks for | Where this repo shows it |
|---|---|
| Agentic AI, agentic use cases end to end | `core/`, 4 scenarios, real Gemini runs |
| Architectural governance, technology decisions | `docs/adr/`, `docs/interview/market-benchmark.md` |
| Optimise for performance and **cost** | step and action budgets, token counts in `meta.tokens`, model fallback |
| Structure technical ambiguity, first design to validated implementation | `specs/releases/SPEC-v*.md`: stories, acceptance criteria, tests |
| Uses AI daily in design, review, testing | Built with AI coding agents; decisions and review by me (see `specs/README.md`) |
| Lead and mentor teams, set direction | One-page docs, folder map, playbook anyone can pick up |
| Critical infrastructure, regulation | Allowlist, protected stateful services, human approval switch, audit trail in every report |

## Domain transfer (live extension idea)

The design is domain-neutral.

Same architecture, new `sim/`: a smart-meter gateway outage in a utility. Tools and guardrails change in data, not in the loop. Shows the design is domain-neutral.
