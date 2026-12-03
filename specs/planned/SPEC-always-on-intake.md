---
type: Spec
title: SPEC planned always-on alert intake
status: planned
---
# SPEC (planned): always-on alert intake

Draft, waiting for owner approval (mock first). It has no issue or version yet and gets both when scheduled.

**Goal:** the agent watches around the clock. The four alerts at 03:14 are simply the first trigger: they arrive, are grouped into one incident, and start one agent run with no human involved.
**Users:** the on-call engineer, who is woken only by an escalation.
**Success:** a replayed 03:14 alert burst becomes exactly one incident and one run, within 5 seconds of arrival.
**Out of scope:** real monitoring vendors (a generic JSON webhook only), concurrent fixes on the same service, learning from past incidents.

Today a run is started by a command, or by the nightly CI job that replays the 03:14 incident. This replaces the command with an always-on intake.

## Acceptance criteria

### N1 Alert intake
- **AC-N1.1** A valid alert posted to the intake creates an incident record. *Test: planned*
- **AC-N1.2** An invalid or unauthenticated alert is rejected and nothing runs. *Test: planned*

### N2 Grouping
- **AC-N2.1** Alerts about related services within 5 minutes join one incident. *Test: planned*
- **AC-N2.2** The four 03:14 alerts produce exactly one incident. *Test: planned*

### N3 Always-on runner
- **AC-N3.1** One agent run starts per new incident, with a limit on concurrent runs. *Test: planned*
- **AC-N3.2** If the runner restarts, open incidents resume or escalate; none is lost. *Test: planned*

### N4 Owner control
- **AC-N4.1** A kill switch switches the agent to recommend-only without a restart. *Test: planned*
- **AC-N4.2** A health endpoint reports the runner alive and the last incident time. *Test: planned*

## Tasks

- [ ] N1 Mock of the flow (alerts, intake, runs, report) for owner approval
- [ ] N2 Intake and grouping (S1, S2)
- [ ] N3 Runner with concurrency limit and recovery (S3)
- [ ] N4 Kill switch and health (S4)
- [ ] N5 Nightly CI replays the 03:14 burst through the intake
