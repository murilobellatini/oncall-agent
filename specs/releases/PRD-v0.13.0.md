---
type: PRD
title: PRD v0.13.0 No epics: PRD, spec and tasks, with GitHub issues as the backlog
release: v0.13.0
spec: specs/SPEC.md
status: shipped
backfilled: false
---
# PRD v0.13.0: No epics: PRD, spec and tasks, with GitHub issues as the backlog

**Problem:** epics added a layer between the PRD and the tests, and the owner's requests had no visible queue.
**Goal:** a simpler spec-driven model (PRD, then spec, then tasks, then tests, then release) and a backlog the owner steers on GitHub: every request becomes an issue first, and only issues marked `ready` are built.

## Scope

- Living `specs/SPEC.md` replaces the epic files; each criterion still names its test
- A task checklist in every release PRD; the SDD diagrams show PRD, spec, task, test, release
- Backlog intake: issues labelled proposed, ready, doing, done; a backlog-request issue template; the PR template asks for the issue
- `/spec` replaces `/epic`
- A brief for NotebookLM that produces a six-slide answer to the assignment

**Out of scope:** a GitHub Project board (needs a token scope), making the repository public.

## Spec

Documentation and process release. Checks: traceability report reads `specs/SPEC.md`, OKF and PRD hygiene tests, slide budget, browser tests.

## Tasks

- [x] Create `specs/SPEC.md` and remove the epics
- [x] Add Tasks to every release PRD and the template
- [x] Update diagrams, skills, constitution and docs
- [x] Add the backlog intake rule and issue template
- [x] Write `docs/notebooklm-brief.md`

## Evidence

Filled at release.
