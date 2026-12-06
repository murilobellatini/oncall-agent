---
type: Process
title: How I work: spec-driven development
description: Owner decides, AI drafts, builds and proves it. The workflow, its safeguards and the evidence.
---
![sdd](assets/banners/sdd.svg)

I decide what is built and which architecture calls to make. The AI does the heavy lifting: it drafts the spec, shows a mock, writes the tests and the code, and proves each step. Nothing is built before I approve the mock and the acceptance criteria, and nothing reaches production without my explicit approval.

![lifecycle](assets/diagrams/sdd-lifecycle.svg)

I am in the loop at three gates only: the idea, the approval of the mock and criteria, and the production release. Everything between is AI work that I can review at any time.

![ways](assets/banners/ways.svg)

The board has six columns. I act in blue, the agent in orange, and every step has a check that code runs.

![ways of working](assets/diagrams/ways-of-working.svg)

- **Spec:** a PRD per release, acceptance criteria in Given/When/Then in one SPEC file per release, tasks, a test strategy. Skill: `.claude/skills/spec`.
- **Deliver:** small slices, tests first, a tag and changelog per release, status after every slice. Skill: `.claude/skills/deliver`.
- **Pragmatic by design:** the whole ceremony is a PRD, a spec and a checklist, not a process document.

## Every line is traceable

![trace](assets/diagrams/sdd-trace.svg)

Each source requirement maps to a story, each story to acceptance criteria, each criterion to a named test, and each test to a release. The full chain for this repo is in [SPEC](../specs/SPEC.md).

## Isolation is enforced

![isolation](assets/diagrams/sdd-isolation.svg)

Isolation is code, not a promise: `tests/conftest.py` removes the API key and blocks the network in every test, `scripts/hooks/pre-push` stops red tests from being pushed, and production is off unless approved.

## Evidence

![stats](assets/diagrams/sdd-stats.svg)

The numbers are counted from the repo by `scripts/generators/make_diagrams.py` each time it runs, not typed by hand.

## Use it with your own AI tool

`AGENTS.md` holds the workflow and is read by Codex directly. Claude Code, Copilot, Cursor and Gemini each have a one-line pointer to it. `/spec <idea>` starts the spec skill. The principles and the check that enforces each are in [CONSTITUTION.md](../CONSTITUTION.md).
