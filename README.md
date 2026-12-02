# Incident Response Agent (take-home)

Autonomous agent for the 03:14 UTC incident: `fraud-detection-service v2.3.1` leaks DB sessions,
`postgres-primary` pool exhausts, `payment-service` and `checkout-service` degrade.
Raw Gemini function-calling loop, no framework, ~600 lines of Python.

## Run

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
echo "GEMINI_API_KEY=your-key" > .env          # git-ignored
.venv/bin/python run.py                         # clean scenario, real Gemini (gemini-2.5-flash)
.venv/bin/python run.py --scenario rollback_fails   # tool failure: rollback blocked, agent must escalate
.venv/bin/python run.py --scenario injection        # a log line tries to hijack the agent
.venv/bin/python run.py --scenario flaky_tools      # tool timeouts, retried once
.venv/bin/python run.py --require-approval rollback_deployment   # human y/N before an action
.venv/bin/python -m pytest -q                   # 10 tests, no network, no cost
```

`--offline` replays a scripted fake LLM. It exists for tests and as a demo backup if wifi dies. It is not the submission.
Every run prints `REASONING` and `DECISION` per step, then the report, and saves JSON to `runs/`.

## Architecture

```
 alerts ──► ┌────────────────────────────── Agent loop (agent.py) ───────────────────────────┐
            │  Gemini (function calling) ──► proposed call(s) + rationale                    │
            │            ▲                          │                                        │
            │            │                          ▼                                        │
            │   result / denial / error     Guard (guardrails.py)  allowlist, rollback-first,│
            │            ▲                  protected svcs, budgets ── deny ──► back to model│
            │            │                          │ allow                                  │
            │            │                          ▼                                        │
            │            └──── Tools (tools.py) ◄──► World (world.py, simulated fintech)     │
            │                         │ if it changed something                              │
            │                         ▼                                                      │
            │               Verify: harness reads the 4 alert metrics vs SLO                 │
            └─► submit_report ──► Finalize: harness decides status, pages if not healthy ────┘
                                          ▼
                                   IncidentReport (report.py)
```

**Why this loop:** a plain ReAct-style tool loop. The incident is open-ended (what to look at depends on what
was found), so a fixed pipeline would be brittle. A planner/executor or multi-agent split adds latency and failure modes
for a 12-step problem. Autonomy lives in the model; safety lives in code around it.

**Four design choices that matter:**
1. **Guardrails are code, not prompt.** The model can ask for anything; `Guard` allows or denies. A denial goes back as a tool result so the model can adapt.
2. **The harness verifies, the model does not self-grade.** After any change, the harness waits for metrics to settle and reads the four alert metrics against SLO. Final status is computed from that, never from the model's claim (`meta.status_overridden` shows when they disagree).
3. **Split of trust in the report.** The model writes judgment (root cause, confidence, evidence, ruled out, risks, follow-ups). The harness writes facts (timeline, actions with outcomes, status, escalation, tokens). A model cannot forge its own audit trail.
4. **Escalation is a floor.** If not verifiably healthy, or confidence < 0.7, or no valid report within the step budget, the harness pages on-call itself.

## Guardrails (all in `guardrails.py`)

| Rule | Why |
|---|---|
| Tool allowlist; unknown tools denied | Model cannot invent actions |
| Rollback only to the previous version of a service deployed in the last 60 min | Bounded blast radius, reversible |
| Restart denied on a recently deployed service until rollback was tried | Restart hides a leak; rollback fixes it |
| `postgres-primary` protected: no restart, no scale | Stateful, humans only |
| `scale_out` denied for DB clients while pool >= 90% | More replicas = more connections = worse |
| Max 3 mutating actions, max 12 steps (last 2 steps only allow report or page) | Cost and runaway control |
| Confidence < 0.7 -> forced page | Do not act or close on a guess |
| Optional `--require-approval` | Human-in-the-loop switch per tool |
| Log lines matching injection patterns are flagged | Prompt-injection defense in depth (code guard is the real defense) |

## IncidentReport

`status` (RESOLVED/ESCALATED), `summary`, `root_cause {description, category, culprit_service, confidence}`, `evidence[]`,
`timeline[]`, `actions[] {args, outcome, verified_healthy}`, `ruled_out[]`, `residual_risk[]`, `follow_ups[] {owner, priority}`,
`escalation {paged, team, reason}`, `meta {tokens, tool_errors, guardrail_denials, injection_flags, status_overridden}`.
Designed for an on-call human at 3am: first 3 lines answer "what, why, did it work".

## Assumptions

- Previous version is known-good (rollback target is the prior release). A rollback never needs a DB migration undo.
- Alert metrics and SLOs are the definition of healthy (p99 < 600ms, errors < 0.5%, pool < 70%, memory < 70%).
- The agent runs with its own service account holding only these 9 tools. Stubs are deterministic; real tools would add auth, audit, rate limits.
- One incident at a time. 03:16 start (2 min after alerts).

## Tradeoffs: considered and rejected

- **Framework (LangGraph, ADK):** hides the loop I need to explain and change live. Raw loop is 150 lines.
- **Multi-agent / planner-executor:** more tokens and handoff failures for no gain at this size.
- **Letting the model judge success:** it can be wrong or flattered by a partial recovery. Verification is code.
- **Restart as first fix:** fast but masks the leak, and the stopgap scenario proves it returns. Rollback first.
- **Always autonomous / always ask a human:** the first is unsafe, the second is a pager with extra steps. Safe actions run, risky ones are denied or escalated.
- **Structured output for everything:** used only at the end (`submit_report`) and validated; the middle stays flexible.

## Extend live (where to change what)

| Curveball | Change |
|---|---|
| New tool | add function + entry in `_SPECS` (`tools.py`); allowlist is automatic via `TOOLS` |
| New guardrail | add `_check_<toolname>` in `guardrails.py` |
| New scenario | add to `scenarios()` and data in `world.py`; script in `fake_llm.py` for tests |
| Tool failure | `fail_tools={"tool": n}` makes it time out n times |
| Second incident | extend `BRIEF`, `SERIES`, `LOGS`; add a per-incident `Agent` run or a queue |
| Cost cap | `Policy.max_steps`; tokens already counted in `meta.tokens`, add a token budget check in `run()` |
| Human approval | `--require-approval <tool>` already wired; swap `approver` for Slack/ticket |
