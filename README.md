![hero](docs/banners/hero.svg)

**What it is:** a 24/7 on-call AI agent that handles incidents so you don't have to. The 3 a.m. bad deploy is its first case: it finds the cause, applies the safest fix, checks that it worked, and wakes a human only if it must. Product requirements: [specs/PRD.md](specs/PRD.md).

**Try it in one minute:** `./setup.sh` then `.venv/bin/python run.py --offline` (no key needed). With a free Gemini key, drop `--offline` to use the real model.

**Why trust it:** safety rules live in code, not in the prompt; the harness checks the metrics instead of believing the model; every acceptance criterion maps to a passing test; it runs for real every night in CI ([Actions ↗](https://github.com/murilobellatini/oncall-agent/actions "Opens an external site")).

**SRE** = Site Reliability Engineering, the practice of keeping production systems reliable. This agent does an SRE's first-responder job at 3 a.m.

**v0.2.1** · Apache-2.0 · 18 tests, no network · 4 scenarios · real Gemini runs in [docs/sample-runs](docs/sample-runs/)

## Start here (2 minutes)

This table is a map: pick the row that matches what you want and open the file.

| I want to... | Open |
|---|---|
| Know why it exists (PRD) | [specs/PRD.md](specs/PRD.md); one PRD per release in [specs/releases](specs/releases/README.md) |
| Open source and contributing | [docs/open-source.md](docs/open-source.md), [CONTRIBUTING.md](CONTRIBUTING.md) |
| Watch it work (playground) | [Open the slides, chapter 6 ↗](https://muriloapps.dpdns.org/downloads/oncall-agent/#play "Opens an external site") |
| See the pitch as slides | [Open the rendered slides ↗](https://muriloapps.dpdns.org/downloads/oncall-agent/ "Opens an external site") · file: [docs/index.html](docs/index.html) |
| Understand the design | [docs/architecture.md](docs/architecture.md) |
| See why, and what was rejected | [docs/decisions.md](docs/decisions.md) |
| See what exists in the market, and why build | [docs/market-benchmark.md](docs/market-benchmark.md) |
| See the fit with the role | [docs/industry-ai-fit.md](docs/industry-ai-fit.md) |
| See requirements and acceptance criteria | [specs/EPIC-001](specs/EPIC-001-autonomous-incident-response.md) |
| Read the loop | [src/incident_agent/core/agent.py](src/incident_agent/core/agent.py) |
| See the safety rules | [src/incident_agent/safety/guardrails.py](src/incident_agent/safety/guardrails.py) |
| See the report schema | [src/incident_agent/report/schema.py](src/incident_agent/report/schema.py) |
| See the quality and security gates | [docs/guardrails-and-security.md](docs/guardrails-and-security.md) |
| Follow the rules (human or AI) | [CONSTITUTION.md](CONSTITUTION.md), [AGENTS.md](AGENTS.md), [skills](docs/skills.md) |
| See each criterion pass (traceability) | [docs/traceability.md](docs/traceability.md) |
| See how I work (spec-driven) | [docs/sdd.md](docs/sdd.md) |
| Read the numbers (p99, SLO) | [docs/metrics-explained.md](docs/metrics-explained.md) |
| Run it | below |

## Run

One setup script, then one command per scenario. Every run prints `REASONING` and `DECISION` per step, then the report, and saves JSON to `runs/`.

```bash
./setup.sh                      # venv + deps + tests. Optional: ./setup.sh path/to/file-with-GEMINI_API_KEY
.venv/bin/python run.py                                  # clean scenario, real Gemini
.venv/bin/python run.py --scenario rollback_fails        # rollback blocked: agent must page
.venv/bin/python run.py --scenario injection             # a log line tries to hijack the agent
.venv/bin/python run.py --scenario flaky_tools           # tool timeouts, retried once
.venv/bin/python run.py --require-approval rollback_deployment   # human y/N before an action
.venv/bin/python run.py --offline                        # scripted fake LLM, no key (backup only)
```

Key: `GEMINI_API_KEY` in env or a git-ignored `.env` (free AI Studio key works). Model: `GEMINI_MODEL`, default `gemini-flash-latest`, with fallback when Google returns 503.

![incident](docs/banners/incident.svg)

The test incident: `fraud-detection-service v2.3.1` deploys at 03:11 UTC and leaks DB sessions. By 03:14 the Postgres pool is full, `payment-service` p99 goes 480 to 2400 ms, `checkout-service` errors go 0.1 to 4.2%. Correct fix: roll back.

![loop](docs/banners/loop.svg)

Three rules shape the loop:

1. **Model proposes, code disposes.** Allowlist, rollback-before-restart, protected Postgres, budgets, all in `safety/`.
2. **The harness verifies.** After any change it reads the alert metrics. The model never grades itself.
3. **Split of trust.** The model writes judgment. The harness writes facts: timeline, actions, status, escalation.

![overview](docs/diagrams/overview.svg)

More diagrams are in [docs/architecture.md](docs/architecture.md).

![architecture](docs/banners/architecture.svg)

The code is split in layers, one job each:

```
src/incident_agent/
  core/     the loop (agent.py) and prompts
  llm/      Gemini client (raw HTTP, model fallback) + scripted fake for tests
  tools/    9 tools: read_tools, action_tools, registry (= the allowlist)
  safety/   policy (limits as data), guardrails (allow/deny), injection flagging
  report/   IncidentReport schema + terminal renderer
  sim/      deterministic fake fintech: services, metrics, logs, scenarios
tests/      unit/ (one layer each)   scenarios/ (end to end, scripted LLM)
specs/      EPIC-001: stories + acceptance criteria, each linked to a test
docs/       slides, architecture, decisions, playbook, sample runs, banners, reference
scripts/    make_banners.py, make_diagrams.py
run.py      CLI        setup.sh  one-command setup        VERSION · CHANGELOG.md
```

Dependencies point down only: `core` uses everything, `sim` uses nothing. Replace `sim/` with real APIs and nothing else changes.

![guardrails](docs/banners/guardrails.svg)

Nine rules in code limit what the model can do. Each rule and its reason:

| Rule | Why |
|---|---|
| Tool allowlist | Model cannot invent actions |
| Rollback only to previous version, only if deployed in last 60 min | Small blast radius, reversible |
| Restart denied until rollback was tried | Restart hides a leak |
| `postgres-primary` protected | Stateful, humans only |
| Scale-out denied for DB clients while pool >= 90% | More replicas, more connections |
| Page denied before a safe fix was tried (except last 2 steps) | Page only when it cannot resolve |
| Max 3 actions, 12 steps | Cost and runaway control |
| Confidence < 0.7, unhealthy, or no report forces a page | Escalation is a floor |
| Injection patterns in logs flagged | Defence in depth |

![report](docs/banners/report.svg)

The report has these fields:

`status` · `summary` · `root_cause {description, category, culprit_service, confidence}` · `evidence[]` · `timeline[]` ·
`actions[] {args, outcome, verified_healthy}` · `ruled_out[]` · `residual_risk[]` · `follow_ups[] {owner, priority}` ·
`escalation {paged, team, reason}` · `meta {tokens, tool_errors, guardrail_denials, injection_flags, status_overridden}`.

## Extend live

Each likely change request maps to one place in the code:

| Curveball | Where |
|---|---|
| New tool | function in `tools/`, entry in `registry.py` (allowlist is automatic) |
| New guardrail | `_check_<tool>` in `safety/guardrails.py`, limits in `safety/policy.py` |
| New scenario | `sim/scenarios.py` and data in `sim/data.py` |
| Tool failure | `fail_tools={"tool": n}` times out n times |
| Cost cap | `Policy.max_steps`; tokens are in `meta.tokens`, add a budget check in `core/agent.py` |
| Human approval | `--require-approval <tool>`; swap `approver` for chat or ticketing |
| Second incident | one `Agent` per incident, lease on mutating tools per service |

## Releases and CI

Each version is tagged and has a [release ↗](https://github.com/murilobellatini/oncall-agent/releases "Opens an external site") with its changelog. GitHub Actions runs the tests and the traceability report on every push and pull request, and runs the four scenarios against real Gemini every night at 03:14 UTC, checking each result against its expected outcome. Setup: add the repo secret `GEMINI_API_KEY`.

## Ready for any AI

![ai tools](docs/diagrams/ai-tools.svg)

The repo carries its own process, so any AI coding tool can pick it up: `AGENTS.md` is the single source (Codex reads it directly), and Claude Code, GitHub Copilot, Cursor and Gemini CLI each point to it. Six skills hold the work process: `spec`, `deliver`, `mock`, `decide`, `hooks`, `visual-docs` (index in [docs/skills.md](docs/skills.md)). In Claude Code, `/epic <idea>` starts `spec`; Copilot has the same prompt. Run `scripts/install-hooks.sh` once to block pushes with failing tests.

## Open source

Apache-2.0 licensed and built on open source (Python, requests, pytest). Contributions follow the spec-driven path in [CONTRIBUTING.md](CONTRIBUTING.md); the full list of what it stands on is in [docs/open-source.md](docs/open-source.md). The repository is private for now and opens once the owner of the original exercise agrees.

## License

Apache-2.0 (see [LICENSE](LICENSE), [NOTICE](NOTICE)). Links marked ↗ leave this repo.
