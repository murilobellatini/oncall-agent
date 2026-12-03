---
type: PRD
title: PRD v0.18.0 Typed steps in logs and reports
release: v0.18.0
version: 0.18.0
issue: 55
spec: SPEC-v0.18.0.md
status: built
backfilled: false
---
# PRD v0.18.0: Typed steps in logs and reports

**Issue:** [#55](https://github.com/murilobellatini/oncall-agent/issues/55) | **Version:** 0.18.0 | **SPEC:** [SPEC-v0.18.0](SPEC-v0.18.0.md)

**Problem:** a step in the log or the report does not say what it was. The deck guesses it from tool names and error text (`kind()` in `docs/site/deck.js`), so colours can be wrong and nobody can filter a run by type.
**Goal:** every step carries a `type` and a `category`, in the log and in the report JSON. The deck colours and legend read those fields. 15 criteria in the SPEC, all tested with no real LLM.

## Scope

- Step model: type (reasoning, action, observation, guard decision) and category (read, guarded action, failsafe), set by the loop in `core/agent.py`, never by the model
- Report JSON: new `steps` list, added without changing any existing field
- Run log: the type in plain words at the start of every step
- Deck: `scripts/make_deck.py` and `docs/site/deck.js` read the fields and draw a legend; no guessing
- The 4 sample runs carry the fields (regeneration needs the owner's approval, see the SPEC)
- Tests with the scripted offline mode, no network, no cost

**Out of scope:** changing the model prompt, the guard rules, the tools, the status logic, the simulation.

## Tasks

- [x] Tests first: `test_steps`, new cases in `test_report` and `test_answer_deck`, a log-format test in `test_loop`
- [x] `report/steps.py`: the step record, the type and category names, one place
- [x] `core/agent.py`: emit each step once, to the log and to the list
- [x] `report/schema.py`: `steps` field and `meta.schema_version` (render text unchanged)
- [x] `scripts/make_deck.py`, `docs/site/deck.js`, `docs/site/deck.css`: read the fields, add the legend
- [x] Sample runs: free backfill with `scripts/backfill_steps.py`, marked derived (open question 1, option B)
- [x] Bump `VERSION` to 0.18.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-TS1.1 to AC-TS5.2 in [SPEC-v0.18.0](SPEC-v0.18.0.md): step model, report, log, deck, samples.

## Risks

- A report is a contract. The change only adds a field, so old readers keep working; this PRD is the proposal and the owner approves it by merging.
- The log format changes, and `make_deck.py` parses it today. The deck stops parsing text and reads JSON instead.
- Real run cost: about 82k tokens and 34 model calls for the 4 runs, on the free tier. Needs approval.
- A real model may phrase things differently, so a regenerated deck can read differently from today.

## Acceptance

All AC-T criteria pass in the [traceability report](../../docs/traceability.md); the owner read one new log and saw the legend in the deck.

## Evidence

Filled at release.
