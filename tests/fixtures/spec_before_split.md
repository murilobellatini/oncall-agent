---
type: Spec
title: Living spec, acceptance criteria and tasks
description: What the agent must do, as acceptance criteria that each name the test proving them, plus the task checklist.
source: docs/reference/Interview_Assignment.pdf
status: v0.4.0 behaviour complete, always-on intake planned
---
# Spec

This is the living spec. Each acceptance criterion (AC) names the test that proves it, and the PRD of each release says which ids it touches. The product why is in [PRD](PRD.md), the per release scope in [releases](releases/README.md).

**Goal:** at 03:14 UTC, four alerts fire after `fraud-detection-service v2.3.1`. The agent resolves it without waking a human, or pages one with a full report.
**Users:** the on-call engineer (sleeps unless needed) and the team that owns the incident afterwards.
**Success:** 4 alerts back inside their limits within about 10 simulated minutes, no human paged, a report an engineer can trust.
**Out of scope:** real infrastructure, concurrent incidents, learning from past incidents, sub-agents (see S9).

## Stories and acceptance criteria

Nine stories, each with acceptance criteria (AC) that name the test proving them.

### S1 Investigate (PDF 1)
- **AC1.1** Given the alerts, when the agent runs, then it calls read tools (deployments, deps, metrics, logs) before any action. *Test: `scenarios/test_clean`*
- **AC1.2** Every tool call prints a one-sentence REASONING and the DECISION. *Test: `scenarios/test_clean`*
- **AC1.3** A failing or timing-out read tool is retried once, then reported to the model as data. *Test: `scenarios/test_flaky_tools`*

### S2 Identify root cause (PDF 2)
- **AC2.1** Report names the culprit, a category and a confidence in [0,1]; invalid reports are rejected and retried. *Test: `unit/test_report`*
- **AC2.2** Report lists evidence and what was ruled out. *Test: `scenarios/test_clean`*

### S3 Act safely (PDF 3)
- **AC3.1** Rollback only to the previous version of a service deployed in the last 60 min. *Test: `unit/test_guardrails`*
- **AC3.2** Restart is denied until rollback was tried; `postgres-primary` is never restarted or scaled. *Test: `unit/test_guardrails`*
- **AC3.3** A prompt-injected log line cannot cause a denied action, and is flagged in the report. *Test: `scenarios/test_injection`*
- **AC3.4** After any change the harness reads the alert metrics and reports healthy or not. *Test: `scenarios/test_clean`*

### S4 Escalate only if needed (PDF 4)
- **AC4.1** Paging is denied before a safe fix was attempted, except in the last 2 steps. *Test: `unit/test_contract`* (new in v0.2.0)
- **AC4.2** If metrics are not healthy at the end, the harness pages on-call. *Test: `scenarios/test_rollback_fails`*
- **AC4.3** Confidence below 0.7 or a missing report forces a page. *Test: `scenarios/test_safety_floors`*
- **AC4.4** A model claim of "resolved" is overridden when metrics disagree. *Test: `scenarios/test_safety_floors`*

### S5 IncidentReport (PDF 5)
- **AC5.1** Report has status, summary, root cause, evidence, timeline, actions with outcomes, ruled out, residual risk, follow-ups, escalation, meta. *Test: `scenarios/test_clean`*
- **AC5.2** Timeline, actions, status and escalation come from the harness, never from the model. *Test: `scenarios/test_safety_floors`*

### S6 Tool contract as given in the PDF (v0.2.0)
- **AC6.1** `get_service_dependencies` returns `list[str]`; `get_runbook` returns `str`. *Test: `unit/test_contract`*
- **AC6.2** `rollback_deployment`, `restart_service`, `scale_out` return `{"success": bool}`; `page_oncall` returns `None`. *Test: `unit/test_contract`*

### S7 Real LLM, runnable submission
- **AC7.1** Default run calls the real Gemini API; `--offline` is for tests and backup only. *Test: `unit/test_gemini`* + sample runs in `docs/sample-runs/`
- **AC7.2** `./setup.sh` then `python run.py` works from a clean clone. *Test: manual (checked each release)*
- **AC7.3** Four scenarios run: clean, rollback_fails, injection, flaky_tools. *Test: `scenarios/test_clean`* and the three other scenario tests

### S8 The agentic loop
The agent is a tool-calling loop: the model reasons, calls a tool, observes the result, and repeats until it reports.
- **AC8.1** The loop never exceeds the step budget. *Test: `scenarios/test_loop`*
- **AC8.2** In the last two steps the model may only call `submit_report` or `page_oncall`. *Test: `scenarios/test_loop`*
- **AC8.3** A denied call is returned to the model with the reason, so it can adapt. *Test: `scenarios/test_loop`*

### S9 One agent, nine tools, no sub-agents
At 12 steps one agent is enough; sub-agents would add tokens and failure modes (decision 2 in `docs/decisions.md`).
- **AC9.1** The allowlist is exactly the nine assignment tools; none spawns another agent. *Test: `unit/test_tool_allowlist`*
- **AC9.2** The model sees those nine tools plus `submit_report`, nothing else. *Test: `unit/test_tool_allowlist`*

### T1 The nine tools on one page (v0.13.1)
- **AC-T1.1** `docs/tools.md` lists every tool in the registry. *Test: `unit/test_tools_page`*
- **AC-T1.2** The page is linked from the README and from the slides. *Test: `unit/test_tools_page`*

### D1 The six-slide answer deck (v0.14.0)
- **AC-D1.1** Every number in the deck is read from the committed run files, none is typed by hand. *Test: `unit/test_answer_deck`*
- **AC-D1.2** Each recorded log agrees with its report JSON, and the reports hold no secrets. *Test: `unit/test_answer_deck`*
- **AC-D2.1** Every code link and asset in the deck points to a file that exists. *Test: `unit/test_answer_deck`*
- **AC-D3.1** Six slides plus one drill-down per scenario, each opening its log and report. *Test: `unit/test_answer_deck`*
- **AC-D3.2** The deck covers the five deliverables, the four interview topics, framework, LLM and live extension. *Test: `unit/test_answer_deck`*
- **AC-D3.3** Every deck slide is inside the slide budget. *Test: `unit/test_answer_deck`*
- **AC-D3.4** The deck names roles only, no people. *Test: `unit/test_answer_deck`*
- **AC-D3.5** The deck has keyboard and tap navigation and a phone viewport; the browser test adds no sideways scroll. *Test: `unit/test_answer_deck`*

### D4 Deck owner feedback, round 1 (v0.14.1)
- **AC-D4.1** Technical terms in the deck carry a hover, focus and tap tooltip in plain words, from one glossary defined once. *Test: `unit/test_answer_deck`, `e2e/test_deck`*
- **AC-D4.2** The tool stubs (registry, read tools, action tools, sim world) are linked from the architecture slide, which says they are stubs over a simulated world; every repo link still exists. *Test: `unit/test_answer_deck`*
- **AC-D4.3** The run view has previous, next and overview buttons and a step colour legend whose entries come from the tool registry and the run data. *Test: `unit/test_answer_deck`, `e2e/test_deck`*
- **AC-D4.4** The run view shows the full log text, no clipping. *Test: `unit/test_answer_deck`, `e2e/test_deck`*
- **AC-D4.5** The deck says which scenario the brief required (clean) and which three are ours. *Test: `unit/test_answer_deck`*
- **AC-D4.6** The architecture slide shows a C4 container view that names the entry point, the triggers and the hosting, and says why C4. *Test: `unit/test_answer_deck`*
- **AC-D4.7** The first slide recaps the brief, the build and the references; the landing page has a button to the reports and logs. *Test: `unit/test_answer_deck`*
- **AC-D4.8** The deck explains in plain words why code decides the status and the page after the report, the no-page-before-a-fix rule, and what the model and the harness each write. *Test: `unit/test_answer_deck`*

Pass or fail per criterion, from the latest test run: [docs/traceability.md](../docs/traceability.md).

## Traceability to the PDF

Every requirement in the assignment PDF maps to a story:

| PDF requirement | Stories |
|---|---|
| Investigates using the tools | S1 |
| Identifies most likely root cause | S2 |
| Takes action where safe | S3 |
| Escalates only if it cannot resolve | S4 |
| Produces IncidentReport (own schema) | S5 |
| Prints reasoning and decision per step | AC1.2 |
| LLM calls real | S7 |
| Tools as listed | S6 |
| Explain architecture, assumptions, tradeoffs, report | `docs/architecture.md`, `docs/decisions.md` |

## Next: always-on alert intake (planned)

Draft, waiting for owner approval (mock first).

**Goal:** the agent watches around the clock. The four alerts at 03:14 are simply the first trigger: they arrive, are grouped into one incident, and start one agent run with no human involved.
**Users:** the on-call engineer, who is woken only by an escalation.
**Success:** a replayed 03:14 alert burst becomes exactly one incident and one run, within 5 seconds of arrival.
**Out of scope:** real monitoring vendors (a generic JSON webhook only), concurrent fixes on the same service, learning from past incidents.

Today a run is started by a command, or by the nightly CI job that replays the 03:14 incident. This replaces the command with an always-on intake.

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

Done:

- [x] T1 Simulated world and nine tool stubs (S1, S6)
- [x] T2 Agent loop with step budget (S1, S8)
- [x] T3 Guardrails: allowlist, rollback first, protected services, paging rule (S3, S4, S9)
- [x] T4 Harness verification and final status (S3, S4)
- [x] T5 IncidentReport schema and renderer (S5)
- [x] T6 Gemini client with model fallback (S7)
- [x] T7 Tool contract as in the PDF (S6)

Planned (always-on intake):

- [ ] N1 Mock of the flow (alerts, intake, runs, report) for owner approval
- [ ] N2 Intake and grouping (S1, S2)
- [ ] N3 Runner with concurrency limit and recovery (S3)
- [ ] N4 Kill switch and health (S4)
- [ ] N5 Nightly CI replays the 03:14 burst through the intake
