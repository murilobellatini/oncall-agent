---
type: Spec
title: SPEC v0.14.1 Deck owner feedback, round 1
release: v0.14.1
version: 0.14.1
prd: PRD-v0.14.1.md
status: done
backfilled: true
---
# SPEC v0.14.1: Deck owner feedback, round 1

**PRD:** [PRD-v0.14.1](PRD-v0.14.1.md) | **Version:** 0.14.1. Moved here from the former single `specs/SPEC.md`; ids did not change.

## Test strategy

Every criterion names its test. Tests run locally with fakes: no network, no cost.

## Acceptance criteria

### D4 Deck owner feedback, round 1 (v0.14.1)
- **AC-D4.1** Technical terms in the deck carry a hover, focus and tap tooltip in plain words, from one glossary defined once. *Test: `unit/test_answer_deck`, `e2e/test_deck`*
- **AC-D4.2** The tool stubs (registry, read tools, action tools, sim world) are linked from the architecture slide, which says they are stubs over a simulated world; every repo link still exists. *Test: `unit/test_answer_deck`*
- **AC-D4.3** The run view has previous, next and overview buttons and a step colour legend whose entries come from the tool registry and the run data. (Replaced by AC-TS4.3 in v0.18.0: the legend now shows step types.) *Test: `unit/test_answer_deck`, `e2e/test_deck`*
- **AC-D4.4** The run view shows the full log text, no clipping. *Test: `unit/test_answer_deck`, `e2e/test_deck`*
- **AC-D4.5** The deck says which scenario the brief required (clean) and which three are ours. *Test: `unit/test_answer_deck`*
- **AC-D4.6** The architecture slide shows a C4 container view that names the entry point, the triggers and the hosting, and says why C4. *Test: `unit/test_answer_deck`*
- **AC-D4.7** The first slide recaps the brief, the build and the references; the landing page has a button to the reports and logs. *Test: `unit/test_answer_deck`*
- **AC-D4.8** The deck explains in plain words why code decides the status and the page after the report, the no-page-before-a-fix rule, and what the model and the harness each write. *Test: `unit/test_answer_deck`*

## Tasks

- [x] Glossary tooltips, C4 view, run view, recap slide (D4)
