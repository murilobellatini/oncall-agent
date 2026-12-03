---
type: Index
title: Source index
description: The product: the agent code.
---
# Src: the product, the agent and its six layers

The package is `incident_agent/`. Layers, dependencies point down only:

- `core/`: the agent loop
- `llm/`: Gemini client and a scripted fake
- `tools/`: read and action tools, the registry is the allowlist
- `safety/`: policy, guardrails, injection checks
- `report/`: incident report schema and renderers
- `sim/`: the deterministic fake world and its scenarios

Picture: [architecture](../docs/assets/diagrams/architecture.svg). Run it with `run.py` in the root.
