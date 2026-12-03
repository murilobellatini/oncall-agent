---
type: Analysis
title: Market benchmark - build or buy
description: What exists for AI incident response (SRE agents), and where this repo chooses to focus.
updated: 2026-12-02
---
![benchmark](../assets/banners/benchmark.svg)

**SRE** = Site Reliability Engineering: the practice of keeping production systems reliable. This agent does the first-responder job of an SRE on call.
↗ marks a link that leaves this repo. Sources are mostly vendor blogs: treat claims as unverified.

## What exists

AI incident response is a crowded market of commercial, cloud and open-source tools. Seven product groups, with sources:

| Product | Type | What it is (per sources) | Source |
|---|---|---|---|
| Datadog Bits AI SRE | Commercial, in-platform | Investigates alerts inside Datadog; strongest where your data already lives there | [Better Stack comparison ↗](https://betterstack.com/community/comparisons/ai-sre-tools?format=markdown "Opens an external site") |
| PagerDuty SRE Agent | Commercial, on-call platform | Investigates, proposes fixes | [Better Stack comparison ↗](https://betterstack.com/community/comparisons/ai-sre-tools?format=markdown "Opens an external site") |
| incident.io AI SRE | Commercial, incident platform | Works from Slack, uses incident history | [Dash0 comparison ↗](https://www.dash0.com/comparisons/datadog-bits-ai-alternatives "Opens an external site") |
| Resolve AI, Cleric, Traversal | Commercial startups | Vendor-neutral investigation; Cleric reported as diagnose-only | [Better Stack on Cleric ↗](https://betterstack.com/community/comparisons/cleric-alternatives/ "Opens an external site") |
| Azure SRE Agent | Cloud vendor | Generally available since March 2026 | [The New Stack ↗](https://thenewstack.io/azure-sre-agent-operations/?p=22836801 "Opens an external site") |
| AWS DevOps Agent | Cloud vendor | Leans to investigate and recommend over auto-action | [The New Stack ↗](https://thenewstack.io/ai-devops-vs-sre-agents-compare-ai-incident-response-tools "Opens an external site") |
| HolmesGPT, K8sGPT, Aurora | Open source (HolmesGPT is CNCF Sandbox, Apache 2.0) | Mostly read-only investigation, fixes need human approval | [HolmesGPT README ↗](https://raw.githubusercontent.com/HolmesGPT/holmesgpt/master/README.md "Opens an external site") |

## Patterns across the market

Investigation is common and autonomous fixing is rare. Three patterns:

1. **Investigation is well covered.** Almost everyone does "find the likely root cause".
2. **Autonomy is earned in tiers.** [Google's SRE guidance ↗](https://sre.google/resources/practices-and-processes/ai-engineering-reliable-operations/ "Opens an external site") describes agents that start with human-approved actions and gain autonomy as they prove reliable. Some products already act (Azure SRE Agent), others stay read-only (HolmesGPT) or diagnose-only (Cleric, as reported). Evidence is mostly vendor blogs, so this is a pattern, not a count.
3. **Platforms bundle it with their data.** Datadog, PagerDuty and incident.io work best on their own telemetry.

## Build or buy: honest answer

Buy or adopt for real production, build for this take-home.

- For a **real production incident** at a company, buy or adopt first (HolmesGPT is a credible open base). Do not rebuild what exists.
- For **this take-home**, the point is to show design judgment, so building a small raw loop is right: nothing hidden, easy to change live.

## Where this repo focuses (what the market is thin on)

This repo focuses on safe autonomy, where the market is thin. Six focus areas and where each lives:

| Focus | Why it matters | Where |
|---|---|---|
| Guardrails as code, not prompt | Safe autonomy is the gap; prompts can be injected | `safety/` |
| Harness verifies, model does not grade itself | Trustworthy "resolved" | `core/agent.py` |
| Split of trust in the report | Auditable by design | `report/` |
| Escalation as a floor | A human is paged whenever not verifiably healthy | `core/agent.py` |
| Replayable scenarios | Foundation for an eval harness | `sim/`, `tests/scenarios/` |
| Open source, Apache-2.0 | Adoptable and auditable by enterprises | `LICENSE` |

## What I would reuse instead of rebuild

Integrations come from the ecosystem, the core stays small. Reuse: telemetry connectors (MCP servers for logs and metrics), paging (PagerDuty API), runbook storage. The agent core stays small; integrations come from the ecosystem.
