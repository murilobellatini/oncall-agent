---
type: PRD
title: PRD v0.15.0 Spec and PRD review gate
release: v0.15.0
version: 0.15.0
issue: 47
spec: SPEC-v0.15.0.md
status: in progress
backfilled: false
---
# PRD v0.15.0: Spec and PRD review gate

**Issue:** [#47](https://github.com/murilobellatini/oncall-agent/issues/47) (folds in #62) | **Version:** 0.15.0 | **SPEC:** [SPEC-v0.15.0](SPEC-v0.15.0.md)

**Problem:** the spec lives in one big `specs/SPEC.md`, written straight on a branch, and nothing stops a build PR that has no reviewed spec. The owner cannot review one issue's spec on its own.
**Goal:** every issue has one PRD and one SPEC file, naming the same issue and version, reviewed in a draft PR before any build. A CI check fails a PR without the pair. The 19 criteria in the SPEC are all tested.

## Scope

- One `PRD-vX.Y.Z.md` and one `SPEC-vX.Y.Z.md` per issue in `specs/releases/`, with the same `issue` and `version` in the header
- Split `specs/SPEC.md` into per-release files (past releases too, no huge file stays); keep a short index; traceability tests and scripts read the new files
- Tasks and what was done live per release (`## Tasks` in each SPEC, shown in the traceability report)
- A note in `specs/README.md`: this repo uses a custom light spec-driven method, with the trade-offs against spec kits
- Remove the empty `specs/mocks` folder
- CI check `scripts/check_spec_pair.py`: the PR needs the pair, both files agree, they link each other
- Draft PRs hold the specs; the build gate skips drafts; a spec PR needs a card in Specification, Spec Review or In Development (gate 0)
- The constitution, skills `spec`, `board`, `issue` and `close` say it once
- The issue links both files and fills the `PRD` field

**Out of scope:** branch protection (needs a paid plan, issue #9), auditing who moved a card, changing the agent code in `src/`.

## Tasks

- [ ] Tests first: `test_check_spec_pair`, `test_spec_migration`, `test_trace_report`, draft cases in `test_check_go_gate`
- [ ] `scripts/check_spec_pair.py` and its CI job `specs`
- [ ] Skip drafts in the `gate` job; gate 0 rule in `scripts/check_go_gate.py`
- [ ] Per-release `## Tasks` and the tasks column in `scripts/trace_report.py`
- [ ] Method note in `specs/README.md`; remove `specs/mocks`
- [ ] Split `specs/SPEC.md` into `SPEC-v*.md` files and rewrite it as an index
- [ ] Point `scripts/trace_report.py`, `scripts/make_playground.py`, `scripts/make_diagrams.py`, `scripts/release_notes.py` at the new files
- [ ] Update `CONSTITUTION.md`, `AGENTS.md`, `specs/TEMPLATE-PRD.md`, new `specs/TEMPLATE-SPEC.md`, skills, docs
- [ ] Bump `VERSION` to 0.15.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-R1.1 to AC-R8.1 in [SPEC-v0.15.0](SPEC-v0.15.0.md): layout, migration, the CI check, the gates, the issue links, tasks per release, the method note, no empty folders.

## Risks

- A wrong split loses a criterion. The migration test counts them before and after.
- Red checks do not block a merge while `main` is unprotected; the owner merges, the agent does not merge on red.
- Moves of a card cannot be audited reliably, so gate 2 stays a written rule.
- The draft PR check reads the board with `BOARD_TOKEN`; without it the check is skipped, as today.

## Acceptance

All AC-R criteria pass in the [traceability report](../../docs/traceability.md); the owner read one PRD and SPEC pair.

## Evidence

Filled at release.
