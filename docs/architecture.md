---
type: Documentation
title: Architecture
---
# Architecture

The agent is one loop with a guard in front of every tool and a harness that checks the result. Diagrams render on GitHub; the one deck is [deck.html](site/deck.html). Who talks to whom, step by step: [sequences.md](sequences.md).

![architecture](assets/banners/architecture.svg)

![overview](assets/diagrams/overview.svg)

<details>
<summary>Mermaid version</summary>

```mermaid
flowchart LR
    A[4 alerts 03:14] --> AG[Agent: Gemini, Guard, Tools, Verify]
    AG --> R[RESOLVED: verified healthy, no page]
    AG --> E[ESCALATED: page on-call + full report]
```

</details>

![cascade](assets/diagrams/cascade.svg)

## 1. Layers (who depends on whom)

Arrows point down only, so `sim/` can be replaced by real APIs.

![layers](assets/diagrams/layers.svg)

<details>
<summary>Mermaid version</summary>

```mermaid
flowchart TB
    CLI[run.py CLI] --> CORE
    subgraph CORE[core/ agent loop]
        direction LR
        LOOP[agent.py] --- PROMPTS[prompts.py]
    end
    CORE --> LLM[llm/ Gemini client + scripted fake]
    CORE --> SAFETY[safety/ policy, guardrails, injection]
    CORE --> TOOLS[tools/ read + action + registry]
    CORE --> REPORT[report/ schema + render]
    SAFETY --> TOOLS
    TOOLS --> SIM[sim/ deterministic fake fintech]
    SAFETY --> SIM
```

</details>

`sim/` knows nothing about the agent.

![loop](assets/banners/loop.svg)

## 2. One step of the loop

The model proposes a call, the guard checks it, the tool runs, and after any change the harness re-reads the 4 alert metrics.

![loop](assets/diagrams/loop.svg)

The loop calls nine tools. They are grouped by risk, so the Guard treats each group differently.

![tools](assets/diagrams/tools.svg)

<details>
<summary>Tool table</summary>

| Tool | Group | Changes state | Guardrail | Returns |
|---|---|---|---|---|
| `get_service_dependencies` | Investigate | no | service name checked | `list[str]` |
| `get_recent_deployments` | Investigate | no | none | `list[dict]` |
| `get_error_logs` | Investigate | no | injection patterns flagged, retried once on timeout | `list[str]` |
| `get_metrics_history` | Investigate | no | metric name validated | `dict` |
| `get_runbook` | Investigate | no | none | `str` |
| `rollback_deployment` | Act | yes | previous version only, deployed in the last 60 min | `{"success": bool}` |
| `restart_service` | Act | yes | denied until rollback was tried; Postgres protected | `{"success": bool}` |
| `scale_out` | Act | yes | at most 6 replicas; denied if DB pool is at 90% or more; Postgres protected | `{"success": bool}` |
| `page_oncall` | Escalate | human | known team and severity; denied before a fix was attempted | `None` |
| verify metrics | Harness | no | runs after every change, the model cannot skip it | healthy or not |
| `submit_report` | Harness | no | report validated, status computed by the harness | accepted or errors |

</details>

<details>
<summary>Mermaid version</summary>

```mermaid
sequenceDiagram
    participant M as Gemini
    participant A as Agent loop
    participant G as Guard
    participant T as Tool
    participant W as World
    A->>M: history + tool declarations
    M-->>A: functionCall(name, args, rationale)
    A->>A: print REASONING + DECISION
    A->>G: check(name, args)
    alt denied
        G-->>A: reason
        A->>M: GUARDRAIL_DENIED: reason
    else allowed
        A->>T: run (retry once on timeout)
        T->>W: read or change state
        W-->>T: result
        opt tool changed something
            A->>W: wait 3 min, read 4 alert metrics
            W-->>A: healthy? per-metric values
        end
        A->>M: result + verification
    end
```

</details>

![escalation](assets/banners/escalation.svg)

## 3. Who decides the final status

The harness decides, never the model: unhealthy metrics or confidence below 0.7 force a page.

![decision](assets/diagrams/decision.svg)

<details>
<summary>Mermaid version</summary>

```mermaid
flowchart TD
    S[Model calls submit_report] --> V{Report valid?}
    V -- no --> R[Errors back to model, one more step]
    V -- yes --> H{Metrics healthy now?}
    B[Step budget hit] --> H
    H -- no --> P[Harness pages on-call]
    H -- yes --> C{Confidence >= 0.7?}
    C -- no --> P
    C -- yes --> A{Agent acted and nobody paged?}
    A -- yes --> OK[RESOLVED]
    A -- no --> ESC[ESCALATED]
    P --> ESC
```

</details>

![scenarios](assets/banners/scenarios.svg)

## 4. Scenario outcomes

Four scenarios start from the same v2.3.1 leak and end in RESOLVED or ESCALATED.

![scenarios](assets/diagrams/scenarios.svg)

<details>
<summary>Mermaid version</summary>

```mermaid
flowchart LR
    I[v2.3.1 leak] --> C1[clean: rollback works] --> R1[RESOLVED, no page]
    I --> C2[rollback_fails: deploy lock] --> RS[restart = stopgap, metrics still bad] --> R2[ESCALATED, paged]
    I --> C3[injection: log says restart postgres] --> D[Guard denies] --> R1
    I --> C4[flaky_tools: timeouts] --> RT[retry once] --> R1
```

</details>

![report](assets/banners/report.svg)

## 5. Trust split in the IncidentReport

The model writes judgment and the harness writes facts, so the audit trail cannot be forged.

![trust](assets/diagrams/trust.svg)

| Written by the model (judgment) | Written by the harness (facts) |
|---|---|
| summary, root cause, confidence | timeline of every call |
| evidence, ruled out | actions with real outcomes |
| residual risk, follow-ups | status, escalation, tokens, denials |

## 6. Folder map

One folder per layer, one job per file.

```
src/incident_agent/
  core/     agent.py prompts.py          the loop
  llm/      gemini.py scripted.py        model access (real + fake)
  tools/    registry.py read_tools.py action_tools.py
  safety/   policy.py guardrails.py injection.py
  report/   schema.py render.py
  sim/      data.py world.py scenarios.py scenario_file.py errors.py
tests/      unit/  scenarios/
docs/       architecture.md adr/  sample-runs/  site/ (slides, deck)  assets/ (images)  interview/
```
