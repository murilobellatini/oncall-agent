---
type: Documentation
title: The nine tools
description: What each tool does, what it returns, what it assumes and which guard stands in front of it.
---
# The nine tools

The agent can call exactly nine tools, all stubs over a simulated world ([registry](../src/incident_agent/tools/registry.py)). Five only read, three change state, one pages a human. Assumptions are design choices of this repo, not facts about real systems; the guards are described in [architecture](architecture.md).

| Tool | What it does | Returns | Assumption | Guard |
|---|---|---|---|---|
| `get_service_dependencies` | Lists who a service depends on and who depends on it | `list[str]` | Dependencies are a fixed map in the simulation | Service name checked |
| `get_recent_deployments` | Lists deployments of all services in the last N minutes | `list[dict]` | A rollback shows up as a new event | None |
| `get_error_logs` | Returns WARN, ERROR and FATAL lines of a service | `list[str]` | Log text is untrusted data | Injection patterns flagged; one retry on timeout |
| `get_metrics_history` | Returns one metric as 2-minute points, 2 to 120 minutes back | `dict` | Six metrics exist per service | Metric name validated; one retry on timeout |
| `get_runbook` | Returns the runbook for an issue type | `str` | Four issue types have a runbook | None |
| `rollback_deployment` | Rolls a service back to a previous version | `{"success": bool}` | The previous version is known good | Previous version only, deployed in the last 60 min |
| `restart_service` | Restarts a service; temporary relief only | `{"success": bool}` | A restart hides a bad deploy but does not fix it | Denied until a rollback was tried; Postgres protected |
| `scale_out` | Adds replicas to a stateless service | `{"success": bool}` | More replicas help only a CPU-bound service | At most 6 replicas; denied if the DB pool is at 90% or more; Postgres protected |
| `page_oncall` | Pages a human team with a severity and a summary | `None` | A page is the last resort | Known team and severity; denied before a fix was attempted |

Every call also carries a one-sentence `rationale`, and any mutating tool is followed by the harness re-reading the four alert metrics.
