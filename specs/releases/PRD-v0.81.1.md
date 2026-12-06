---
type: PRD
title: PRD v0.81.1 Sequence diagrams
release: v0.81.1
version: 0.81.1
issue: 177
spec: SPEC-v0.81.1.md
status: in-progress
---
# PRD v0.81.1: Sequence diagrams

**Issue:** [#177](https://github.com/murilobellatini/oncall-agent/issues/177) | **Version:** 0.81.1 | **SPEC:** [SPEC-v0.81.1](SPEC-v0.81.1.md)

**Problem:** the docs show layers and the loop as boxes, but not who calls whom, in order, in the real code.
**Goal:** seven sequence diagrams, each checked against the source, so a newcomer can follow a run from start to saved files.

## Scope

- New page [docs/sequences.md](../../docs/sequences.md): agent loop, run.py start, guard, end of a run, verbose recorder, journey build, benchmark and `dev.sh add`
- Linked from the docs index and the architecture page

**Out of scope:** any change in `src/`, `run.py` or `scripts/`.

## Tasks

- [x] Test first: `tests/unit/test_sequence_docs.py`
- [x] `docs/sequences.md`, links in `docs/README.md` and `docs/architecture.md`
- [x] `VERSION` 0.81.1, `CHANGELOG.md`

## Spec

Criteria SD1.1 to SD1.3 in [SPEC-v0.81.1](SPEC-v0.81.1.md).

## Acceptance

Read the diagrams: [sequences.md](../../docs/sequences.md) (owner).

## Evidence

`tests/unit/test_sequence_docs.py`.
