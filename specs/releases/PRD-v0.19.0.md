---
type: PRD
title: PRD v0.19.0 Diagram of the ways of working
release: v0.19.0
version: 0.19.0
issue: 48
spec: SPEC-v0.19.0.md
status: in progress
backfilled: false
---
# PRD v0.19.0: Diagram of the ways of working

**Issue:** [#48](https://github.com/murilobellatini/oncall-agent/issues/48) | **Version:** 0.19.0 | **SPEC:** [SPEC-v0.19.0](SPEC-v0.19.0.md)

**Problem:** the flow is written in the constitution, the skills and the board, but nowhere can you see it at a glance: who moves a card, where you decide, which check guards which step.
**Goal:** one animated diagram of the six columns, built from `scripts/board_names.py`, showing your gates, the agent's steps and each enforcement as real or planned. A test fails if a column name is old or a shown check does not exist. The 12 criteria in the SPEC are all tested.

## Scope

- One diagram `ways-of-working` and one banner, made by `scripts/make_diagrams.py` and `scripts/make_banners.py`, same style as the other animated diagrams
- Column names, who acts and colours read from `scripts/board_names.py`; nothing typed twice
- Your gates 0, 1, 2 and the agent's two moves (Specification to Spec Review, In Development to Acceptance)
- Your three views: Backlog list, Board, Your turn
- Enforcements per step, each `real` (exists in CI, a hook or a script) or `planned` (spec and PRD pair [#47](https://github.com/murilobellatini/oncall-agent/issues/47), no deep nesting [#53](https://github.com/murilobellatini/oncall-agent/issues/53))
- Linked from the README, `docs/sdd.md` and the answer deck, one short paragraph each
- `tests/unit/test_ways_diagram.py`

**Out of scope:** changing the flow, the columns or any check; building #47 or #53; a new page.

## Tasks

- [ ] Tests first: `tests/unit/test_ways_diagram.py` (names, enforcements, links, banner)
- [ ] The enforcement list in `scripts/make_diagrams.py` (step, label, reference, real or planned)
- [ ] `ways_of_working()` diagram, light and dark variants, written to `docs/diagrams/`
- [ ] Banner entry in `scripts/banners.json`, regenerate with `scripts/make_banners.py`
- [ ] Link from `README.md`, `docs/sdd.md` and the deck, one short paragraph each
- [ ] Bump `VERSION` to 0.19.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-W1.1 to AC-W5.2 in [SPEC-v0.19.0](SPEC-v0.19.0.md): content, names, enforcements, links, look.

## Risks

- The diagram drifts from the flow. The test reads the same names file as the board scripts and the CI file, so a rename or a removed check fails it.
- A planned check ships and the label stays `planned`. The test fails when a planned check already exists, so the label must change.
- Too much text on one picture. One line per check, the budget is in the SPEC.

## Acceptance

All AC-W criteria pass in the [traceability report](../../docs/traceability.md); you read the diagram once and it matches how you work.

## Evidence

Filled at release.
