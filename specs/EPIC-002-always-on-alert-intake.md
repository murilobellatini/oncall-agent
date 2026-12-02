---
type: Epic
title: EPIC-002 Always-on alert intake
description: Draft. Make the agent run continuously: every alert starts an investigation by itself.
status: draft, waiting for owner approval (mock first)
---
# EPIC-002 Always-on alert intake

**Goal:** the agent watches around the clock. The four alerts at 03:14 are simply the first trigger: they arrive, are grouped into one incident, and start one agent run with no human involved.
**Users:** the on-call engineer, who is woken only by an escalation.
**Success:** a replayed 03:14 alert burst becomes exactly one incident and one run, within 5 seconds of arrival.
**Out of scope:** real monitoring vendors (a generic JSON webhook only), concurrent fixes on the same service, learning from past incidents.

Today a run is started by a command, or by the nightly CI job that replays the 03:14 incident. This epic replaces the command with an always-on intake.

## Stories and acceptance criteria

### S1 Alert intake
- **AC1.1** A valid alert posted to the intake creates an incident record. *Test: planned*
- **AC1.2** An invalid or unauthenticated alert is rejected and nothing runs. *Test: planned*

### S2 Grouping
- **AC2.1** Alerts about related services within 5 minutes join one incident. *Test: planned*
- **AC2.2** The four 03:14 alerts produce exactly one incident. *Test: planned*

### S3 Always-on runner
- **AC3.1** One agent run starts per new incident, with a limit on concurrent runs. *Test: planned*
- **AC3.2** If the runner restarts, open incidents resume or escalate; none is lost. *Test: planned*

### S4 Owner control
- **AC4.1** A kill switch switches the agent to recommend-only without a restart. *Test: planned*
- **AC4.2** A health endpoint reports the runner alive and the last incident time. *Test: planned*

## Tasks

- [ ] T1 Mock of the flow (alerts, intake, runs, report) for owner approval
- [ ] T2 Intake and grouping (S1, S2)
- [ ] T3 Runner with concurrency limit and recovery (S3)
- [ ] T4 Kill switch and health (S4)
- [ ] T5 Nightly CI replays the 03:14 burst through the intake

## Traceability

The PRD goal "runs 24/7" ([PRD](PRD.md)) maps to S1 to S4.
