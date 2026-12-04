---
type: PRD
title: PRD v0.47.0 Incident report journey build
release: v0.47.0
version: 0.47.0
issue: 76
spec: SPEC-v0.47.0.md
status: draft
backfilled: false
---
# PRD v0.47.0: Incident report journey build

**Issue:** [#76](https://github.com/murilobellatini/oncall-agent/issues/76) | **Version:** 0.47.0 | **SPEC:** [SPEC-v0.47.0](SPEC-v0.47.0.md)

**Problem:** the page of [v0.34.0](PRD-v0.34.0.md) is one view of a run. The paged person needs a chat message, a 10-second report and a follow-up issue, linked to each other, for every case, with steps in provable order.
**Goal:** one command turns every case (4 sample runs and every scenario in the code) into chat message, report, issue and email, 0 scenario-specific words in the templates, 9 of 9 assignment items checked in CI.

## Scope

- Schema 3: severity, do-now line, next update, blocker, a harness timestamp on every step (a [contract proposal](SPEC-v0.47.0.md#contract-proposal) first)
- Templates taken from the [approved mock](../../docs/site/mocks/journey/index.html) for chat, report, issue, email; resolved variant
- `scripts/dev.sh journey`: all cases, new cases live, publish to the Pi, own `--help`, hint at the end
- CI job that renders every case and checks assignment A1 to A9, writing limits, order and links
- Hand-off of the deck slide to [#89](https://github.com/murilobellatini/oncall-agent/issues/89)

**Out of scope:** real Slack, Teams, GitHub, PagerDuty or mail calls (stubs); a web app; the deck slide itself (#89); the ADR and mock ([PRD v0.38.0](https://github.com/murilobellatini/oncall-agent/blob/docs/adr-journey/specs/releases/PRD-v0.38.0.md), draft [PR #84](https://github.com/murilobellatini/oncall-agent/pull/84)).

## Tasks

- [x] Wave 1, parallel: schema fields and harness timestamps; limits and writing rule in the prompt
- [x] Wave 2, parallel: templates for chat, report, issue, email
- [ ] Wave 3, parallel: CLI and Pi publish; CI render-all job
- [ ] Wave 4: browser tests, deck hand-off to #89
- [x] Bump `VERSION` to 0.47.0, `CHANGELOG.md`

## Spec

Criteria AC-JS1 to AC-JD1 in [SPEC-v0.47.0](SPEC-v0.47.0.md), grouped by theme. The ids of the issue map one to one: AC-W1 is AC-JW1, A1 is AC-JA1, and so on.

## Acceptance

All criteria pass in the traceability report; the owner reads one report in 10 seconds and opens chat, report and issue from each other.

## Evidence

Filled at release: tests, CI run, the Pi links printed by `dev.sh journey`.
