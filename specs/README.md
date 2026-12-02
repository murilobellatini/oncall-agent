---
type: Process
title: Spec-driven development
description: How features enter this repo - PRD/epic first, acceptance criteria, tests, version.
---
![specs](../docs/banners/specs.svg)

# Spec-driven development (SDD)

No feature enters without a spec, acceptance criteria and a test that proves them. Five steps:

1. **Source** in `docs/reference/` (assignment PDF, job posting). Never edited.
2. **Epic** in `specs/EPIC-NNN-*.md`: stories, each with acceptance criteria (AC) in Given/When/Then.
3. **Trace**: every AC names the test that proves it. No test, no "done".
4. **Release**: version bump in `VERSION`, entry in `CHANGELOG.md`, git tag `vX.Y.Z`.
5. **Scope check**: `docs/reference/scope-check.md` compares source vs solution before every release.

Roles: Murilo decides what ships next and the architecture calls. Claude drafts the spec, builds, tests; Murilo approves.

One epic exists so far:

| Doc | Title | Release |
|---|---|---|
| [PRD](PRD.md) | 24/7 on-call AI agent: why, who, roadmap | product level |
| [EPIC-002](EPIC-002-always-on-alert-intake.md) | Always-on alert intake (draft) | after approval |
| [EPIC-001](EPIC-001-autonomous-incident-response.md) | Autonomous incident response | v0.1.0 core, v0.2.0 contract fixes |

## Backlog

- Parallel investigator sub-agents (read-only, same Guard), only when the scenario spans many services.
- Smart-meter outage scenario in `sim/` to show the design is domain-neutral.
