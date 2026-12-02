---
type: Documentation
title: Architecture
---
# Architecture

Diagrams render on GitHub. Slides version: [index.html](index.html).

![architecture](banners/architecture.svg)

![overview](diagrams/overview.svg)

<details>
<summary>Mermaid version</summary>

```mermaid
flowchart LR
    A[4 alerts 03:14] --> AG[Agent: Gemini, Guard, Tools, Verify]
    AG --> R[RESOLVED: verified healthy, no page]
    AG --> E[ESCALATED: page on-call + full report]
```

</details>

![cascade](diagrams/cascade.svg)

## 1. Layers (who depends on whom)

![layers](diagrams/layers.svg)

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

Rule: arrows point down only. `sim/` knows nothing about the agent, so it can be replaced by real APIs.

![loop](banners/loop.svg)

## 2. One step of the loop

![loop](diagrams/loop.svg)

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

![escalation](banners/escalation.svg)

## 3. Who decides the final status

![decision](diagrams/decision.svg)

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

![scenarios](banners/scenarios.svg)

## 4. Scenario outcomes

![scenarios](diagrams/scenarios.svg)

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

![report](banners/report.svg)

## 5. Trust split in the IncidentReport

![trust](diagrams/trust.svg)

| Written by the model (judgment) | Written by the harness (facts) |
|---|---|
| summary, root cause, confidence | timeline of every call |
| evidence, ruled out | actions with real outcomes |
| residual risk, follow-ups | status, escalation, tokens, denials |

## 6. Folder map

```
src/incident_agent/
  core/     agent.py prompts.py          the loop
  llm/      gemini.py scripted.py        model access (real + fake)
  tools/    registry.py read_tools.py action_tools.py
  safety/   policy.py guardrails.py injection.py
  report/   schema.py render.py
  sim/      data.py world.py scenarios.py errors.py
tests/      unit/  scenarios/
docs/       index.html (slides)  architecture.md  decisions.md  INTERVIEW_PLAYBOOK.md  sample-runs/
```
