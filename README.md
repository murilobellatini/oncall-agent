![hero](docs/banners/hero.svg)

An LLM agent that investigates a production incident, fixes what is safe, verifies the fix, and pages a human when it should.
Raw Gemini function-calling loop, no framework. Safety is enforced in code, not in the prompt.

**Slides:** open `docs/index.html` (hosted version: see link in the repo description).
**Diagrams:** [docs/architecture.md](docs/architecture.md) · **Decisions:** [docs/decisions.md](docs/decisions.md) · **Interview notes:** [docs/INTERVIEW_PLAYBOOK.md](docs/INTERVIEW_PLAYBOOK.md) · **Real-model runs:** [docs/sample-runs/](docs/sample-runs/)

![incident](docs/banners/incident.svg)

## The scenario

`fraud-detection-service v2.3.1` is deployed at 03:11 UTC and leaks DB sessions. By 03:14 the Postgres pool is full,
`payment-service` p99 goes 480 to 2400 ms and `checkout-service` errors go 0.1 to 4.2%. Correct fix: roll back.

```mermaid
flowchart LR
    D[03:11 v2.3.1 deploy] --> F[fraud-detection: leaks DB sessions] --> P[(postgres: pool 100%)] --> Pay[payment: p99 2400ms] --> Co[checkout: 4.2% errors]
```

![loop](docs/banners/loop.svg)

## How it works

```mermaid
flowchart LR
    M[Gemini proposes a call + rationale] --> G{Guard allows?}
    G -- no --> M
    G -- yes --> T[Tool runs] --> V[Harness verifies alert metrics] --> M
    M --> R[submit_report] --> F[Harness sets status, pages if not healthy]
```

Three ideas to remember:
1. **Model proposes, code disposes.** Allowlist, rollback-before-restart, protected Postgres, budgets, all in `safety/`.
2. **The harness verifies.** After any change it reads the alert metrics. The model never grades itself.
3. **Split of trust.** The model writes judgment. The harness writes facts: timeline, actions, status, escalation.

![architecture](docs/banners/architecture.svg)

## Folder map

```
src/incident_agent/
  core/     the loop (agent.py) and prompts
  llm/      Gemini client (raw HTTP, model fallback) + scripted fake for tests
  tools/    9 tools: read_tools, action_tools, registry (= the allowlist)
  safety/   policy (limits as data), guardrails (allow/deny), injection flagging
  report/   IncidentReport schema + terminal renderer
  sim/      deterministic fake fintech: services, metrics, logs, 4 scenarios
tests/      unit/ (one layer each)   scenarios/ (end to end with scripted LLM)
docs/       index.html slides · architecture.md · decisions.md · INTERVIEW_PLAYBOOK.md · sample-runs/
run.py      CLI
```

Dependencies point down only: `core` uses everything, `sim` uses nothing. Replace `sim/` with real APIs and nothing else changes.

## Run

```bash
./setup.sh                      # venv + deps + tests; pass a file with GEMINI_API_KEY=... to copy the key
# or by hand: echo "GEMINI_API_KEY=your-key" > .env   (git-ignored; free AI Studio key works)
.venv/bin/python run.py                                  # clean scenario, real Gemini
.venv/bin/python run.py --scenario rollback_fails        # rollback blocked: agent must page
.venv/bin/python run.py --scenario injection             # log line tries to hijack the agent
.venv/bin/python run.py --scenario flaky_tools           # tool timeouts, retried once
.venv/bin/python run.py --require-approval rollback_deployment   # human y/N before an action
.venv/bin/python -m pytest -q                            # no network, no cost
```

`--offline` replays a scripted fake LLM for tests and as a demo backup if the network fails. It is not the submission.
Model: `GEMINI_MODEL` env var, default `gemini-flash-latest`, falls back to other Flash models when Google returns 503.
Each run prints `REASONING` and `DECISION` per step, then the report, and saves JSON to `runs/`.

![guardrails](docs/banners/guardrails.svg)

## Guardrails

| Rule | Why |
|---|---|
| Tool allowlist | Model cannot invent actions |
| Rollback only to previous version, only if deployed in last 60 min | Small blast radius, reversible |
| Restart denied until rollback was tried | Restart hides a leak |
| `postgres-primary` protected | Stateful, humans only |
| Scale-out denied for DB clients while pool >= 90% | More replicas, more connections |
| Max 3 actions, 12 steps | Cost and runaway control |
| Confidence < 0.7, unhealthy, or no report forces a page | Escalation is a floor |
| Injection patterns in logs flagged | Defence in depth |

![report](docs/banners/report.svg)

## IncidentReport

`status` · `summary` · `root_cause {description, category, culprit_service, confidence}` · `evidence[]` · `timeline[]` ·
`actions[] {args, outcome, verified_healthy}` · `ruled_out[]` · `residual_risk[]` · `follow_ups[] {owner, priority}` ·
`escalation {paged, team, reason}` · `meta {tokens, tool_errors, guardrail_denials, injection_flags, status_overridden}`.

## Extend live

| Curveball | Where |
|---|---|
| New tool | function in `tools/`, entry in `registry.py` (allowlist is automatic) |
| New guardrail | `_check_<tool>` in `safety/guardrails.py`, limits in `safety/policy.py` |
| New scenario | `sim/scenarios.py` and data in `sim/data.py` |
| Tool failure | `fail_tools={"tool": n}` times out n times |
| Cost cap | `Policy.max_steps`; tokens are in `meta.tokens`, add a budget check in `core/agent.py` |
| Human approval | `--require-approval <tool>`; swap `approver` for chat or ticketing |
| Second incident | one `Agent` per incident, lease on mutating tools per service |
