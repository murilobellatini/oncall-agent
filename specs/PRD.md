---
type: PRD
title: Product requirements - 24/7 on-call AI agent
description: Why the agent exists, who it is for, what success looks like, and which incident cases come next.
status: v0.4.2 case 1 shipped
---
# PRD: 24/7 on-call AI agent

![prd](../docs/assets/banners/prd.svg)

An AI agent that takes the first shift of every incident, around the clock, so people are woken up only when a human decision is really needed. The 3 a.m. bad deploy is its first case, not its limit: the same loop, tools and guardrails serve any incident that can be investigated with data and fixed with a few safe actions.

## How it runs

The agent is built to run all the time: every alert starts an investigation, and the 3 a.m. alert burst is simply its first trigger. Today a run is started by a command, or by the nightly CI job that replays the 03:14 incident. The always-on intake is planned in [SPEC](SPEC.md) (section Next).

![always on](../docs/assets/diagrams/always-on.svg)

## Problem

- Night pages break sleep and attention, and most are routine.
- The first minutes of an incident are mostly the same: find what changed, read logs and metrics, pick the safest fix.
- Autonomy is earned in tiers: sources describe agents that start recommend-only and gain scoped, reversible actions as they prove reliable. Fixing on its own, with proof that it worked, is the hard part (see `docs/interview/market-benchmark.md`).

## Users

- **On-call engineer:** sleeps unless the agent proves it needs them, then gets a report instead of a blank page.
- **Service owner:** reads one report per incident to learn what happened and what to fix.
- **Engineering leader:** wants safe autonomy, an audit trail and numbers on how it behaves.

## Goals and measures

- Case 1 (bad deploy): resolved without a page in the simulation, in about 10 simulated minutes, with the four alert metrics back inside their limits. Measured every night by `nightly-run`.
- Zero actions outside the guardrails. Measured by the scenario tests.
- Every release traceable from requirement to test. Measured by `docs/traceability.md`.

## Non-goals (today)

Real infrastructure access, concurrent incidents, learning from past incidents, sub-agents.

## Roadmap of cases

Each case is a scenario in `sim/` plus expected outcome plus guardrails, specified in the spec first.

- **Case 1: bad deploy leaks connections (shipped).** Rollback is the fix.
- **Case 2: suspicious sign-in burst (security).** Investigate auth logs, block the source, escalate if an account looks compromised.
- **Case 3: leaked credential in a repository (security).** Revoke and rotate, then page the owner.
- **Case 4: expired certificate (reliability).** Renew if allowed, otherwise page with the exact fix.
- GitHub's coding agent can build a new case from an issue using the template `new-incident-case`; the spec-driven rules in `AGENTS.md` keep it on track.

## Try it, safely

- Today: run it locally in one command (`scripts/dev.sh setup`, then `run.py --offline`, or with a free Gemini key).
- Next: a live demo page behind Google sign-in, opened to chosen people later. Needs its own PRD and a mock first.
