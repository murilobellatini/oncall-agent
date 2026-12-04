---
type: Spec
title: SPEC v0.45.0 Incident report journey
release: v0.45.0
version: 0.45.0
issue: 76
prd: PRD-v0.45.0.md
status: in review
---
# SPEC v0.45.0: Incident report journey

**Issue:** [#76](https://github.com/murilobellatini/oncall-agent/issues/76) | **Version:** 0.45.0 | **PRD:** [PRD-v0.45.0](PRD-v0.45.0.md)

Recommended model: Sonnet. Round 3 of the owner's remarks on #76.

## Test strategy

Unit tests on files, no network, no cost: `tests/unit/test_adr.py`.

## Acceptance criteria

### J1 Decision recorded
- **AC-J1.1** Given the ADR index, when read, then ADR 0014 and its landscape note exist and the ADR links the assignment source. *Test: `unit/test_adr`*

### J2 Mock hosted on the Pi
- **AC-J2.1** Given `docs/site/mocks/journey/`, when read, then it holds index, report and issue pages. *Test: `unit/test_adr`*
- **AC-J2.2** Given `scripts/publish_pi.sh`, when read, then it copies `docs/site/mocks`. *Test: `unit/test_adr`*

### JW5 Issue text in the short style
- **AC-JW5.1** (issue #76 AC-W5) Given the mock follow-up issue, when read, then "What happened" and the description are one short paragraph each, in the report's wording. *Test: `unit/test_journey_mock`*

### JL1 and JL2 Report layout
- **AC-JL1.1** Given the report mock, when the steps list is open and scrolled, then the legend is sticky with a solid background. *Test: `unit/test_journey_mock` (CSS); scroll check by hand, browser test in the build phase*
- **AC-JL2.1** Given the report mock, when read, then its blocks share one column. *Test: planned, browser test in the build phase*

### EV1 to EV4 Event order and timestamps
- **AC-EV1.1** Given a run, when a step event is recorded, then the harness stamps it in UTC, shown as an offset from detection (+0:12), never written by the model. *Test: planned, `unit/test_event_timestamps` (build phase)*
- **AC-EV2.1** Given a report, when rendered, then steps sort by timestamp and each step reads reasoning, action, observation. *Test: `unit/test_journey_mock` (mock) and `unit/test_event_timestamps` (build phase)*
- **AC-EV3.1** Given any committed sample run or scenario, when checked, then timestamps never go backwards, every action has a reasoning before it and every observation an action before it. *Test: planned, `unit/test_event_timestamps` (build phase)*
- **AC-EV4.1** (issue #76 calls these AC-O1 to AC-O4; renamed, AC-O is taken) Given the mock and the follow-up issue, when read, then they show the same order and timestamps. *Test: planned, `unit/test_event_timestamps` (build phase)*

## Tasks

- [x] Test first: `tests/unit/test_adr.py`
- [x] ADR, mock files, publish script
- [x] Test first: `tests/unit/test_journey_mock.py`
- [ ] Browser tests for sticky legend and equal widths (build phase)
- [ ] Test `tests/unit/test_event_timestamps.py` for AC-EV1 to AC-EV4 (build phase)
- [ ] Rebuilt report and deck (later, after the owner's go)

## Mock

Open `docs/site/mocks/journey/index.html`; published under the deck URL at `mocks/journey/`.
