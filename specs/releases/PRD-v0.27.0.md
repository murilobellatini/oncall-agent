---
type: PRD
title: PRD v0.27.0 Close only via Acceptance
release: v0.27.0
version: 0.27.0
issue: 65
spec: SPEC-v0.27.0.md
status: draft
backfilled: false
---
# PRD v0.27.0: Close only via Acceptance

**Issue:** [#65](https://github.com/murilobellatini/oncall-agent/issues/65) | **Version:** 0.27.0 | **SPEC:** [SPEC-v0.27.0](SPEC-v0.27.0.md)

**Problem:** an agent closed [#62](https://github.com/murilobellatini/oncall-agent/issues/62) as merged into [#47](https://github.com/murilobellatini/oncall-agent/issues/47) without Acceptance, so the owner never got gate 2.
**Goal:** one constitution rule and a check: a closed issue whose card is not in Acceptance or Done is caught and moved to Acceptance; every close has a reason comment; the agent ticks what it verified before Acceptance.
**Recommended model:** Sonnet (small scripts, tests and text).

## Scope

- The rule in [CONSTITUTION.md](../../CONSTITUTION.md), once, inside the 900-word cap; the skill `close` points to it.
- `scripts/close_gate.py` (the rules), `scripts/check_close_gate.py` (the report) and `scripts/sync_board.py` (the move).
- Reason comment on every close, drop or merge-into-another; the check flags a closed issue without one.
- Unticked items under `Check before closing`: the agent ticks what it verified, with proof; an item that needs the owner ends with `(owner)`; the check lists both kinds.

**Out of scope:** telling who closed an issue (GitHub does not say), reopening issues, blocking merges.

## Tasks

- [x] Tests first: `tests/unit/test_close_gate.py`
- [x] `scripts/close_gate.py`, `scripts/check_close_gate.py`, `sync_board.py` moves
- [x] Constitution rule and map row within 900 words; skills `close` and `board`
- [x] Bump `VERSION` to 0.27.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-G1.1 to AC-G4.2 in [SPEC-v0.27.0](SPEC-v0.27.0.md).

## Risks

- Old closed issues in Backlog would move to Acceptance on the first sync: that is the point, the owner then moves them to Done.
- A closed issue with unticked agent items stays where it is and is reported, so a merge that auto-closes an issue is not reopened before the agent ticks.

## Acceptance

All AC-G criteria pass in the [traceability report](../../docs/traceability.md); `python scripts/check_close_gate.py` prints `close gate: ok`.

## Evidence

Filled at release.
