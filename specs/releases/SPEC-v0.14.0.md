---
type: Spec
title: SPEC v0.14.0 The six-slide answer deck
release: v0.14.0
version: 0.14.0
prd: PRD-v0.14.0.md
status: done
backfilled: true
---
# SPEC v0.14.0: The six-slide answer deck

**PRD:** [PRD-v0.14.0](PRD-v0.14.0.md) | **Version:** 0.14.0. Moved here from the former single `specs/SPEC.md`; ids did not change.

## Test strategy

Every criterion names its test. Tests run locally with fakes: no network, no cost.

## Acceptance criteria

### D1 The six-slide answer deck (v0.14.0)
- **AC-D1.1** Every number in the deck is read from the committed run files, none is typed by hand. *Test: `unit/test_answer_deck`*
- **AC-D1.2** Each recorded log agrees with its report JSON, and the reports hold no secrets. *Test: `unit/test_answer_deck`*
- **AC-D2.1** Every code link and asset in the deck points to a file that exists. *Test: `unit/test_answer_deck`*
- **AC-D3.1** Six slides plus one drill-down per scenario, each opening its log and report. *Test: `unit/test_answer_deck`*
- **AC-D3.2** The deck covers the five deliverables, the four interview topics, framework, LLM and live extension. *Test: `unit/test_answer_deck`*
- **AC-D3.3** Every deck slide is inside the slide budget. *Test: `unit/test_answer_deck`*
- **AC-D3.4** The deck names roles only, no people. *Test: `unit/test_answer_deck`*
- **AC-D3.5** The deck has keyboard and tap navigation and a phone viewport; the browser test adds no sideways scroll. *Test: `unit/test_answer_deck`*

## Tasks

- [x] Deck built from the committed run files (D1)
