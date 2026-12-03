---
type: Process
title: Spec-driven development
description: How features enter this repo - PRD, spec, tasks, tests, release.
---
![specs](../docs/banners/specs.svg)

# Spec-driven development (SDD)

No feature enters without a PRD, a spec with acceptance criteria, tasks and a test that proves each criterion. The flow is PRD, then SPEC, then TASKS, then tests, then release. Every request, however small, becomes a GitHub issue on the [OnCall Agent Delivery Tracker](https://github.com/users/murilobellatini/projects/1) and gets its own PRD (one issue, one PRD, one release). Only cards in Specification or In Development are specified and built; the PR says `Closes #n`.

1. **Source** in `docs/reference/` (assignment PDF, job posting). Never edited.
2. **PRD** per issue: why and what. It is the release PRD, with `issue: n` in its front matter and a link to the issue. The owner approves it with the mock.
3. **SPEC**: the living acceptance criteria. Every criterion names the test that proves it. No test, no "done".
4. **TASKS**: a checklist in the PRD (and in the spec for planned work), ticked as they are built.
5. **Release**: version bump in `VERSION`, entry in `CHANGELOG.md`, git tag `vX.Y.Z`.
6. **Scope check**: `docs/reference/scope-check.md` compares source vs solution before every release.

Roles: Murilo decides what ships next and the architecture calls. Claude drafts the spec, builds, tests; Murilo approves.

| Artifact | What | Where |
|---|---|---|
| PRD | Why and what, per release | [releases/PRD-vX.Y.Z.md](releases/README.md), product level [PRD.md](PRD.md) |
| SPEC | Living acceptance criteria, each naming its test | [SPEC.md](SPEC.md) |
| TASKS | Checklist of the work | `## Tasks` in each release PRD and in [SPEC.md](SPEC.md) |

## Backlog

- Parallel investigator sub-agents (read-only, same Guard), only when the scenario spans many services.
- Smart-meter outage scenario in `sim/` to show the design is domain-neutral.
