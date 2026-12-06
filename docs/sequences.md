---
type: Documentation
title: Sequence diagrams
---
# Sequence diagrams

Seven pictures of who talks to whom in the code, checked against the source. Each one reads top to bottom. More diagrams: [architecture.md](architecture.md).

## 1. The agent loop

One step of the loop in [agent.py](../src/incident_agent/core/agent.py): the model proposes, the guard decides, the tool runs, the harness checks.

```mermaid
sequenceDiagram
    participant run as run.py
    participant Agent
    participant Model as GeminiClient
    participant Guard
    participant Tools as TOOLS
    participant World
    run->>Agent: run()
    Agent->>Model: system prompt and the brief
    loop up to max_steps
        Model-->>Agent: reasoning and one tool call
        Agent->>Guard: check(tool, args)
        alt denied
            Guard-->>Agent: reason
            Agent->>Model: GUARDRAIL_DENIED
        else allowed
            Agent->>Tools: run the tool
            Tools->>World: read or change
            Tools-->>Agent: result, one retry after a timeout
            opt the tool changes something
                Agent->>World: advance 3 min, read the 4 alert metrics
                World-->>Agent: healthy or not
            end
            Agent->>Model: result and verification
        end
    end
    Model-->>Agent: submit_report
    Agent->>Agent: _finalize sets status, page, timeline
    Agent-->>run: IncidentReport
    Note over run: saves report.json, report.html, verbose.json
```

## 2. How run.py starts

What happens before the first step: options, keys, the world and the model client.

```mermaid
sequenceDiagram
    participant User
    participant run as run.py
    participant settings
    participant scenario_file
    participant World
    participant GeminiClient
    participant ScriptedLLM
    participant Recorder
    User->>run: options
    opt --scenario-file
        run->>scenario_file: load_file
        scenario_file-->>run: scenario, registered
    end
    run->>run: load_dotenv, shell keys win
    alt --offline
        run->>ScriptedLLM: script_for(scenario)
    else live
        run->>GeminiClient: model, GEMINI_TIMEOUT, keys
        Note over GeminiClient: timeout, retry on 503, next model in the chain, next key on 429
        run->>settings: source_of(GEMINI_MODEL)
        settings-->>run: origin and a warning if the shell hides .env
    end
    run->>World: World(scenario)
    opt not --verbosity quiet
        run->>Recorder: Recorder, RecordingAgent
    end
    run->>run: agent.run()
```

## 3. The guard

One tool call through [guardrails.py](../src/incident_agent/safety/guardrails.py) and [policy.py](../src/incident_agent/safety/policy.py).

```mermaid
sequenceDiagram
    participant Agent
    participant Guard
    participant Policy
    participant World
    Agent->>Guard: check(name, args)
    Guard->>Guard: name on the allowlist (TOOLS)
    Guard->>Policy: max_mutations of 3 used up
    alt rollback_deployment
        Guard->>World: recent_deployment within 60 min
        Note over Guard: version must be the previous one
    else restart_service
        Note over Guard: postgres-primary protected, and rollback first after a deploy
    else scale_out
        Guard->>World: pool of postgres-primary
        Note over Guard: 1 to max_replicas, no scaling at 90 percent pool
    else page_oncall
        Note over Guard: known team and severity, denied before a fix unless in the last 2 steps
    end
    Guard-->>Agent: denial reason or None
    Agent->>Agent: approval_required runs the approver hook
```

## 4. How a run ends

The model only submits its judgment. The harness checks it, pages if needed and writes the facts.

```mermaid
sequenceDiagram
    participant Agent
    participant schema as report.schema
    participant World
    participant TOOLS
    participant IncidentReport
    Agent->>schema: validate_agent_fields(submit_report args)
    schema-->>Agent: errors, or none
    Agent->>World: is_healthy() final check
    alt no page yet and unhealthy, confidence under 0.7 or no report
        Agent->>TOOLS: page_oncall to the platform team
        Agent->>Agent: _record_action and forced_page_reason
    end
    Agent->>Agent: status from health, a fix that worked and the page
    Agent->>IncidentReport: steps, timeline, actions, meta
    IncidentReport-->>Agent: report
    Note over Agent: run.py then saves it
```

## 5. The verbose recorder

How `verbose.json` is made in [recorder.py](../src/incident_agent/core/recorder.py), only for `run.py`.

```mermaid
sequenceDiagram
    participant run as run.py
    participant RecordingAgent
    participant RecordingLLM
    participant Model as GeminiClient
    participant Tools as TOOLS
    participant Recorder
    participant verbose as verbose.json
    run->>Recorder: Recorder(scenario, params, world)
    run->>RecordingAgent: RecordingLLM(llm, recorder)
    run->>RecordingAgent: run()
    loop each step
        RecordingAgent->>RecordingLLM: generate(system, history, decls)
        RecordingLLM->>Model: generate (the real client)
        Model-->>RecordingLLM: response
        RecordingLLM->>Recorder: request, full first then only new messages
        RecordingLLM-->>RecordingAgent: response
        RecordingAgent->>RecordingAgent: _call(name, args)
        RecordingAgent->>Tools: the tool (World inside)
        Tools-->>RecordingAgent: return or error
        RecordingAgent->>Recorder: tool name, args, return
    end
    RecordingAgent-->>run: IncidentReport
    run->>Recorder: write(path)
    Recorder->>verbose: scrub keys, save next to report.json
```

## 6. The journey build

From a saved report to the four pages, in [build.py](../src/incident_agent/journey/build.py).

```mermaid
sequenceDiagram
    participant cli as journey.cli
    participant build as journey.build
    participant chat as journey.chat
    participant page as journey.page
    participant evaluation_tab
    participant issue as journey.issue
    participant mail as journey.mail
    participant publish_pi as publish_pi.sh
    cli->>build: report_for(case), build_case(report)
    build->>chat: render_chat
    build->>page: render_page
    page->>evaluation_tab: panel, compared with the golden run
    build->>issue: render_issue
    build->>mail: render_mail
    build-->>cli: files, written to build/journey
    cli->>publish_pi: --publish
    publish_pi->>publish_pi: copy to the Pi site
```

## 7. Benchmark and dev.sh add

One scenario from file to deck, in [add_scenario.py](../scripts/runs/add_scenario.py).

```mermaid
sequenceDiagram
    participant add as add_scenario
    participant Agent
    participant build as journey.build
    participant run as evaluation.run
    participant bench as evaluation.bench
    participant summary as evaluation.summary
    participant compare as evaluation.compare
    participant runs as journey.runs
    participant make_deck
    add->>add: check, load_file and register
    add->>Agent: simulate once, scripted or live
    add->>build: build_case, journey page
    add->>run: run_and_judge
    run->>bench: run_all
    loop each run of the model
        bench->>Agent: one Agent per run, key rotates
        Note over bench: a saved run is skipped, a 429 stops that model
    end
    add->>summary: write summary.json and benchmark.md
    summary->>compare: compare each run with the golden
    add->>runs: render_runs, one page per run
    add->>make_deck: deck-data.js for slide 6
```
