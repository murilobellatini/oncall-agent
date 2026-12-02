---
type: Analysis
title: Fit with the role (Industry AI)
description: How this repo maps to the posting. Facts from the posting only; nothing assumed about SAP internals.
---
![fit](banners/fit.svg)

Role: AI Engineer – Development Expert, Industry AI (the posting names energy and utilities as the team's domain). Source: `docs/reference/job-posting.md`.

| The posting asks for | Where this repo shows it |
|---|---|
| Agentic AI, agentic use cases end to end | `core/`, 4 scenarios, real Gemini runs |
| Architectural governance, technology decisions | `docs/decisions.md`, `docs/market-benchmark.md` |
| Optimise for performance and **cost** | step and action budgets, token counts in `meta.tokens`, model fallback |
| Structure technical ambiguity, first design to validated implementation | `specs/EPIC-001`: stories, acceptance criteria, tests |
| Uses AI daily in design, review, testing | Built with AI coding agents; decisions and review by me (see `specs/README.md`) |
| Lead and mentor teams, set direction | One-page docs, folder map, playbook anyone can pick up |
| Critical infrastructure, regulation | Allowlist, protected stateful services, human approval switch, audit trail in every report |

## Domain transfer (live extension idea)
Same architecture, new `sim/`: a smart-meter gateway outage in a utility. Tools and guardrails change in data, not in the loop. Shows the design is domain-neutral.
