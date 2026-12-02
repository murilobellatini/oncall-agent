---
type: Changelog
title: Changelog
description: Every release with its changes.
---
# Changelog
## 0.8.0 - 2026-12-03
- One PRD per release (specs/releases), backfilled for v0.1.0 to v0.7.0; release notes link to it; a test requires a PRD for the current version.
- Quality and security gates: ruff with security rules, mypy strict, gitleaks, pip-audit, Dependabot, pre-commit and pre-push hooks, SECURITY.md, CODEOWNERS, PR template; docs/guardrails-and-security.md.
- OKF: front matter on all markdown files and a test that enforces it.
- Open decisions tracked as GitHub issues with labels and milestones.
- Slides: the hero and playground narrate one step at a time in plain words, with a phase tracker and an optional raw log.
## 0.7.0 - 2026-12-03
- Slides: playground (replay four real recorded runs, live metric gauges, step and speed controls), try-the-guard widget, animated hero replay, trust counters, agenda in four colour-coded chapters.
- scripts/make_playground.py builds docs/playground-data.js from docs/sample-runs; sample runs refreshed with the current code.
## 0.6.0 - 2026-12-03
- Self-contained for any AI tool: six sanitized work-process skills (spec, deliver, mock, decide, hooks, visual-docs), docs/skills.md, AI-tools diagram.
- Always-on story: PRD section, EPIC-002 draft (alert intake), diagram; trace report supports planned criteria.
## 0.5.1 - 2026-12-03
- Release notes now link PRD, epics, mocks and traceability report at each tag (scripts/release_notes.py); all releases updated.
- Open source: CONTRIBUTING.md, docs/open-source.md (what it is built on, credits), slide and README section.
## 0.5.0 - 2026-12-03
- Repo renamed to oncall-agent; positioned as a 24/7 on-call AI agent with 3 a.m. as case one.
- specs/PRD.md (problem, users, goals, case roadmap), issue template `new-incident-case`.
- Slides rebuilt as the entry point: agenda, storyline, one visual per slide, links to code, favicon, SEO and share-card metadata.
## 0.4.2 - 2026-12-02
- Fix: run.py creates the runs/ folder (found by the first CI nightly run on a clean checkout).
## 0.4.1 - 2026-12-02
- GitHub Actions: `ci` (tests and traceability on every push and PR) and `nightly-run` (4 scenarios against real Gemini at 03:14 UTC, checked against expected outcomes).
- scripts/check_run.py, scripts/publish_pi.sh, GitHub releases for every version.
## 0.4.0 - 2026-12-02
- EPIC-001: PRD block, tasks, S8 (agentic loop) and S9 (one agent, nine tools) with 5 new tests.
- scripts/trace_report.py and docs/traceability.md: pass/fail per acceptance criterion.
- Tools diagram by risk group, hidden tool table, loop diagram says one agent, decision on sub-agents.
## 0.3.1 - 2026-12-02
- docs/sdd.md: visual explanation of the spec-driven workflow (lifecycle, traceability, isolation, evidence), 4 new diagrams, skill visual-docs, slides updated.
## 0.3.0 - 2026-12-02
- Skills `spec` (PRD, mock, ACs, test strategy) and `deliver` (small isolated releases, prod only when approved).
- Isolation: tests block network and real key; pre-push hook.
- docs/metrics-explained.md with p99 diagram: what each alert means and what healthy is.
## 0.2.2 - 2026-12-02
- CONSTITUTION.md with enforcement tests, AGENTS.md and pointers for Claude Code, Copilot, Cursor, Gemini, epic template and /epic command.
## 0.2.1 - 2026-12-02
- Apache-2.0 license, market benchmark, role-fit doc, SRE glossary, banner set extended.
## 0.2.0 - 2026-12-02
- Tool return types match the assignment PDF (S6).
- Paging denied before a safe fix is attempted (AC4.1).
- Specs: EPIC-001 with acceptance criteria.
## 0.1.0 - 2026-12-02
- First working agent: loop, guardrails, verification, report, 4 scenarios, docs.
