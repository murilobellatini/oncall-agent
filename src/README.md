---
type: Index
title: Source index
description: The product: the agent code.
---
# Src: the product, the agent and its layers

The package is `incident_agent/`. Layers, dependencies point down only:

- `core/`: the agent loop
- `llm/`: Gemini client and a scripted fake
- `tools/`: read and action tools, the registry is the allowlist
- `safety/`: policy, guardrails, injection checks
- `report/`: incident report schema, its dataclass parts and renderers
- `sim/`: the deterministic fake world and its scenarios
- `journey/`: the report, chat, issue and email pages of a run
- `evaluation/`: compare a run with its golden

Outside the layers: `words.py` (every fixed word, one `StrEnum` each), `clock.py`, `settings.py`.

Picture: [architecture](../docs/assets/diagrams/architecture.svg). Run it with `run.py` in the root.
