---
type: PRD
title: PRD v0.45.0 Incident report journey
release: v0.45.0
version: 0.45.0
issue: 76
spec: SPEC-v0.45.0.md
status: draft
backfilled: false
---
# PRD v0.45.0: Incident report journey

**Issue:** [#76](https://github.com/murilobellatini/oncall-agent/issues/76) | **Version:** 0.45.0 | **SPEC:** [SPEC-v0.45.0](SPEC-v0.45.0.md)

**Problem:** the report must read in 10 seconds, meet the assignment (A1 to A9) and show what the AI tried and why a human is needed.
**Goal:** one journey on every run: chat message, report page, follow-up GitHub issue; first step is the decision and a clickable mock.

## Scope

- [ADR 0014](../../docs/adr/0014-incident-report-journey.md) and its landscape note (this release)
- Clickable mock in `docs/site/mocks/journey/`, published by `scripts/publish_pi.sh` (this release)
- Later, same issue: rebuilt report from the `IncidentReport` fields, deck shows the same report and explains the journey

**Out of scope:** real Slack, Teams or GitHub calls; a web app.

## Tasks

- [x] ADR 0014, landscape note, index
- [x] Mock files and publish script
- [ ] Owner reviews the mock and the ADR
- [ ] Rebuild the report and the deck (after the owner's go)
- [x] Bump `VERSION` to 0.45.0, `CHANGELOG.md`

## Spec

Criteria AC-J1.1 to AC-J2.2 in [SPEC-v0.45.0](SPEC-v0.45.0.md). Assignment criteria A1 to A9 follow with the build.

## Acceptance

The owner accepts the ADR and the mock; the build then follows in the same issue.

## Evidence

Filled at release: tests and CI run.
