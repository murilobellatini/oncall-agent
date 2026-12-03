---
type: Index
title: Tests index
description: The proof: every criterion has a test.
---
# Tests: the proof, one test per acceptance criterion

Run `.venv/bin/python -m pytest -q`. No network, no cost: the model is a fake.

- `unit/`: fast checks of code, scripts, docs and repo layout
- `scenarios/`: the four incident scenarios end to end with a scripted model
- `e2e/`: browser tests of the slides and the deck (skipped without Chromium)
- `fixtures/`: sample input files
