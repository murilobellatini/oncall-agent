---
type: Process
title: Spec-driven development
description: How features enter this repo - PRD, spec, tasks, tests, release.
---
![specs](../docs/assets/banners/specs.svg)

# Specs: what and why, as spec-driven development (SDD)

No feature enters without a PRD, a spec with acceptance criteria, tasks and a test that proves each criterion. The flow is PRD, then SPEC, then TASKS, then tests, then release. Every request, however small, becomes a GitHub issue on the [OnCall Agent Delivery Tracker](https://github.com/users/murilobellatini/projects/1) and gets its own PRD (one issue, one PRD, one release). Only cards in Specification or In Development are specified and built; the PR says `Closes #n`.

1. **Source** in `docs/reference/` (assignment PDF, job posting). Never edited.
2. **PRD** per issue: why and what, in a draft PR the owner reviews before any build. It is the release PRD, with `issue: n` in its front matter and a link to the issue. The owner approves it with the mock.
3. **SPEC**: one file per issue and version, `specs/releases/SPEC-vX.Y.Z.md`, with the same issue and version as the PRD. Every criterion names the test that proves it. No test, no "done". CI runs `scripts/checks/check_spec_pair.py`.
4. **TASKS**: a checklist in the PRD and in the SPEC, ticked as they are built; the traceability report shows done of total per release.
5. **Release**: version bump in `VERSION`, entry in `CHANGELOG.md`, git tag `vX.Y.Z`.
6. **Scope check**: `docs/reference/scope-check.md` compares source vs solution before every release.

Roles: Murilo decides what ships next and the architecture calls. Claude drafts the spec, builds, tests; Murilo approves.

| Artifact | What | Where |
|---|---|---|
| PRD | Why and what, per release | [releases/PRD-vX.Y.Z.md](releases/README.md), product level [PRD.md](PRD.md) |
| SPEC | Acceptance criteria of one release, each naming its test | [releases/SPEC-vX.Y.Z.md](releases/README.md), index [SPEC.md](SPEC.md) |
| TASKS | Checklist of the work | `## Tasks` in each release PRD and SPEC |

## Method

This repo uses a custom light spec-driven method: two files per issue, a draft PR for the review, and CI checks tied to our board. Short research (2026 comparisons of [GitHub Spec Kit](https://github.com/github/spec-kit), [OpenSpec](https://github.com/Fission-AI/OpenSpec) and [Kiro](https://kiro.dev)) shows the trade-offs:

| | Spec Kit | OpenSpec | Kiro | This repo |
|---|---|---|---|---|
| Weight | heavy, many steps | light, for existing code | IDE-bound | lightest: PRD and SPEC |
| Tools | 30+ agents | any agent | its own agent | any agent, via `AGENTS.md` |
| "Done" | tasks and checklists | loosely defined | EARS and property tests | each criterion names a test, CI checks it |

- Given up: the ready-made tooling and community of a kit; our scripts are ours to maintain.
- Gained: gates tied to our board and a pair check in CI, with nothing to learn first.
- The sources agree each tool suits a different situation; one benchmark that ranks them is a single vendor test, so we do not use it.

## Backlog

- Parallel investigator sub-agents (read-only, same Guard), only when the scenario spans many services.
- Smart-meter outage scenario in `sim/` to show the design is domain-neutral.
