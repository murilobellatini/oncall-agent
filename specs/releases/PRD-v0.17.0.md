---
type: PRD
title: PRD v0.17.0 Decisions as ADRs
release: v0.17.0
version: 0.17.0
issue: 54
spec: SPEC-v0.17.0.md
status: done
backfilled: false
---
# PRD v0.17.0: Decisions as ADRs

**Issue:** [#54](https://github.com/murilobellatini/oncall-agent/issues/54) | **Version:** 0.17.0 | **SPEC:** [SPEC-v0.17.0](SPEC-v0.17.0.md)

**Problem:** decisions sit in one long file (`docs/decisions.md`) and in two other docs, so one decision cannot be linked, dated or replaced on its own.
**Goal:** every decision is one short ADR (architecture decision record) in `docs/adr/`, found from the README, the docs index and the deck. All 12 known decisions are migrated; a check fails on a malformed or duplicate ADR.

## Scope

- Folder `docs/adr/`, files `NNNN-title.md`, each with status, context, decision, consequences (about 15 lines)
- Migrate the 12 decisions in the inventory below; `docs/adr/README.md` is the index
- `docs/decisions.md` is removed; its assumptions and out-of-scope notes move to the index
- Links from `README.md`, `docs/README.md` and the deck (two chips, `docs/site/deck.html`)
- Skill `decide` writes an ADR instead of a line in `decisions.md`
- One constitution sentence: every decision is an ADR
- A light check in `tests/unit/test_adr.py`: required sections, unique numbers

**Out of scope:** changing any decision, the agent code in `src/`, the "Considered and rejected" slide diagram, ADRs for repo process rules (they stay in the constitution).

## Inventory of existing decisions

| # | ADR title | Source |
|---|---|---|
| 0001 | Raw tool-calling loop, no framework | `docs/decisions.md` 1 (also `docs/interview/INTERVIEW_PLAYBOOK.md`) |
| 0002 | One agent, no sub-agents | `docs/decisions.md` 2 and "Would sub-agents help?" |
| 0003 | Guardrails in code | `docs/decisions.md` 3 |
| 0004 | Harness verifies the outcome | `docs/decisions.md` 4 |
| 0005 | Harness writes timeline, actions, status | `docs/decisions.md` 5 |
| 0006 | Rollback before restart | `docs/decisions.md` 6 |
| 0007 | Page is a floor | `docs/decisions.md` 7 |
| 0008 | Rationale on every tool call | `docs/decisions.md` 8 |
| 0009 | Model fallback chain | `docs/decisions.md` 9 |
| 0010 | Deterministic sim with scenarios | `docs/decisions.md` 10 |
| 0011 | Gemini Flash behind one `generate()` | `docs/interview/INTERVIEW_PLAYBOOK.md` "Why Gemini Flash?" |
| 0012 | Build a small loop, do not adopt a product | `docs/interview/market-benchmark.md` "Build or buy" |

Not ADRs: the assumptions and out-of-scope lists (they go to the index), and process rules (constitution).

## Constitution

No room today: 899 of 900 words. The new rule is one sentence in the Docs list, about 25 words with its row in the enforcement map:

> **Decisions as ADRs:** every decision is an ADR in `docs/adr/`; the skill `decide` writes it.

Room is made by condensing, no rule is dropped: the "Sub-agents by default" bullet loses its brief checklist, "Clean up after merge" loses the command list (the enforcement row already names the hook), and "Short writing" loses "One idea per bullet". The word cap stays 900, checked by the existing hygiene test.

## Tasks

- [x] Tests first: `tests/unit/test_adr.py` (see SPEC)
- [x] Write the 12 ADRs and `docs/adr/README.md` (index, assumptions, out of scope)
- [x] Remove `docs/decisions.md`; fix every link to it (`docs/README.md`, `docs/architecture.md`, `docs/guide.md`, `docs/interview/industry-ai-fit.md`, deck chips, `docs/site/deck.html`)
- [x] Add the ADR link to `README.md` and `docs/README.md`
- [x] Change skill `decide` (steps 6 and Output) and `docs/skills.md`
- [x] Condense `CONSTITUTION.md` and add the rule and its map row
- [x] Bump `VERSION` to 0.17.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-A1.1 to AC-A5.2 in [SPEC-v0.17.0](SPEC-v0.17.0.md): format, migration, links, skill, check.

## Risks

- A decision is lost in the move. A test counts the ten numbered decisions and maps each to an ADR.
- Old links to `decisions.md` break. The link check and a grep test cover the repo; outside links are not covered.
- The constitution grows past 900 words. The hygiene test fails first.

## Acceptance

All AC-A criteria pass in the [traceability report](../../docs/traceability.md); the owner read one ADR.

## Evidence

Filled at release.
