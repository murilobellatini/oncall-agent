---
type: Spec
title: SPEC v0.20.0 Deck round 2
release: v0.20.0
version: 0.20.0
issue: 61
prd: PRD-v0.20.0.md
status: draft
---
# SPEC v0.20.0: Deck round 2

**Issue:** [#61](https://github.com/murilobellatini/oncall-agent/issues/61) | **Version:** 0.20.0 | **PRD:** [PRD-v0.20.0](PRD-v0.20.0.md)

The deck answers the brief, one short place per question, details behind a link. Format: `**AC-id** text. *Test: `file`*`.

## Test strategy

- All unit tests, no network, no cost: they read `docs/deck.html`, `docs/deck.js` and `docs/deck-data.js` in `tests/unit/test_answer_deck.py`.
- Failure paths: a missing link, an unlabelled arrow, a slide over budget, a legend colour with no data behind it each fail a test.
- Diagram text is checked in the SVG source from `scripts/make_diagrams.py`; looks are checked by hand with a screenshot at close.

## Acceptance criteria

### D1 Slide one
- **AC-D1.1** Given the first slide, when read, then it says what was asked and what was built, and links `src/incident_agent/core`, `tools` and `safety`. *Test: `unit/test_answer_deck`*
- **AC-D1.2** Given every repo link in the deck, when checked, then each target exists. *Test: `unit/test_answer_deck`*

### D2 One answer per question
- **AC-D2.1** Given the deck, when read, then each of 5 questions (reasoning loop and why, assumptions, trade-offs and why, report and why, safety rules) has exactly one slide with a short answer and a link. *Test: `unit/test_answer_deck`*
- **AC-D2.2** Given the safety slide, when read, then it names the rules `policy.py` enforces and links the file. *Test: `unit/test_answer_deck`*
- **AC-D2.3** Given the assumptions slide, when read, then it names the assumptions on tools, alerts and the system. *Test: `unit/test_answer_deck`*
- **AC-D2.4** Given every slide, when checked, then it is inside the budget. *Test: `unit/test_slides_digestible`*

### D3 Tools and sim
- **AC-D3.1** Given the tools diagram, when read, then it shows read tools, action tools and the sim endpoints, and which call which, each arrow labelled. *Test: `unit/test_answer_deck`*
- **AC-D3.2** Given the diagram, when its links are checked, then `read_tools.py`, `action_tools.py` and `sim/world.py` are linked. *Test: `unit/test_answer_deck`*

### D4 C4 and the person paged
- **AC-D4.1** Given the C4 diagram, when read, then every arrow has a label and every box names its resource. *Test: `unit/test_answer_deck`*
- **AC-D4.2** Given the C4 diagram, when read, then it shows the person paged, who triggers the page (the code, not the report), and how the code checks it. *Test: `unit/test_answer_deck`*
- **AC-D4.3** Given the architecture slide, when read, then it says the agent runs nightly at 03:14 UTC via GitHub Actions, not 24/7, and that 24/7 needs an alert trigger or a 30 minute scan. *Test: `unit/test_answer_deck`*

### D5 Run view legend
- **AC-D5.1** Given the run view, when opened, then one legend shows the 4 step types and 3 categories with their colours, and nothing else. *Test: `unit/test_answer_deck`*
- **AC-D5.2** Given the legend, when its colours are compared with the data, then each comes from `type` or `category`, none from a tool name. Needs #55. *Test: `unit/test_answer_deck`*
- **AC-D5.3** Given the old run view, when compared with the new one, then every piece of information is still reachable. *Test: `unit/test_answer_deck`*

### D6 Trade-offs
- **AC-D6.1** Given the trade-offs slide, when read, then it names each choice with its cost and links its ADR. Needs #54. *Test: `unit/test_answer_deck`*
- **AC-D6.2** Given the ADR links, when checked, then each file exists in `docs/adr/`. *Test: `unit/test_answer_deck`*

## Design

### (a) Slide order

1. The work: asked, built, three code links.
2. The loop: how it reasons and why (ask, check, run, verify).
3. Architecture: C4, tools and sim, nightly note.
4. Assumptions and trade-offs: two short lists, ADR links.
5. The report: what the model writes, what the harness writes, why.
6. Safe operations: the `policy.py` rules.
7. Proof: four runs, with the new legend.

### (b) Mock

See [mock1](../mocks/deck-round2/mock1.html): slide one, the C4 sketch with labelled arrows and the person paged, and the legend. A sketch, not the final look.

### (c) Overlap, one owner per file

- `deck.js` `kind()` and the legend: this release reads the fields #55 adds. It never infers from tool names.
- `docs/adr/`: this release only links. If #54 is not merged, the slide links `decisions.md` and AC-D6 moves to a follow-up.
- `make_diagrams.py`: only this release changes the C4 and adds the tools diagram.

## Open questions for you

1. Seven slides or fold Proof into slide one to keep six?
2. Build now, or wait until #54 and #55 merge?
3. Show the person paged as a role ("on-call engineer") or by name?
4. Keep the nightly note on the architecture slide, or give it its own line on slide one?
5. Legend: colour by type, with category as a border, or the other way round?
