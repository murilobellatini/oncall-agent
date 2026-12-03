---
type: PRD
title: PRD v0.26.0 Deck round 2
release: v0.26.0
version: 0.26.0
issue: 61
spec: SPEC-v0.26.0.md
status: draft
backfilled: false
---
# PRD v0.26.0: Deck round 2

**Issue:** [#61](https://github.com/murilobellatini/oncall-agent/issues/61) | **Version:** 0.26.0 | **SPEC:** [SPEC-v0.26.0](SPEC-v0.26.0.md)

**Problem:** the deck does not answer the brief one question at a time. The reasoning loop has no slide of its own, the tools and the sim are not explained, the C4 arrows have no labels, the person paged is missing, and the run view has too many colours. The interview is Dec 7.
**Goal:** a newcomer finds each of the 5 brief answers in under 10 seconds, on one slide each, details behind a link. Every slide stays inside the budget of `scripts/check_slides.py`.

## Scope

- Slide one says what was asked and what was built, linking `core/`, `tools/` and `safety/`
- One short answer per slide: the reasoning loop and why; assumptions on tools, alerts and system; trade-offs and why; what the report holds and why; the safety rules in `policy.py`
- How the read tools, action tools and sim endpoints interact, in one small diagram
- Architecture as two standard views: a C4 container diagram (labelled arrows, the person paged: who triggers it, how code checks it, the report is not the trigger) and a small C4 deployment diagram that names the resource that runs the agent in each environment (titled "example of today's setup"; GitHub Actions runner for the nightly run, the dev machine for manual runs, Gemini API and the simulated on-call recipient as outside, who gets the incident report with enough to act). A note says a real setup would run on a trigger, on alerts or on a recurring scan. A one-line note and link explain arc42
- A line that the agent runs nightly at 03:14 UTC via GitHub Actions, not 24/7, and what 24/7 would need
- Meaningful colours, the same in the report, the step strip and the legend: red failures and denied actions, amber guard decisions, green success and resolved, blue reasoning, grey plain observations; the legend's red ring matches the real ring on the purple action circle
- Run view: one small compact legend strip (a few dots, one or two words), less clutter, all information kept

**Out of scope:** a diagram for production (none exists; only the nightly and dev environments are drawn), new agent code in `src/`, a real model run, a 24/7 trigger (only explained), new sample runs (that is #55).

## Dependencies

- Legend: [#55](https://github.com/murilobellatini/oncall-agent/issues/55) (typed steps, PR #57) adds `type` and `category` to every step. This release only reads them. It does not add a second way to colour.
- Trade-offs: [#54](https://github.com/murilobellatini/oncall-agent/issues/54) (ADRs, PR #58) creates `docs/adr/`. This release links the ADRs and does not rewrite them.
- Decided: build only after both merge.

## Tasks

- [ ] Tests first: new cases in `tests/unit/test_answer_deck.py`
- [ ] Slide one: asked, built, links to the three code folders
- [ ] Loop slide, assumptions slide, report slide, safety slide: one answer each, one link each
- [ ] Tools and sim diagram (`scripts/make_diagrams.py`)
- [ ] C4 container diagram: labelled arrows, person paged, nightly note
- [ ] C4 deployment diagram (`scripts/make_diagrams.py`): nodes, container instances, legend, true to `nightly-run.yml` and `run.py`
- [ ] Architecture slide shows both views, the deployment one small, with a note that the person paged is simulated; test that the report holds what the recipient needs (AC-DR4.10)
- [ ] One colour map for report, strip and legend; fix the legend's red-ring sample (AC-DR5.5 to DR5.8)
- [ ] Run view: one compact legend strip from `type` and `category` (needs #55)
- [ ] Trade-offs slide links the ADRs (needs #54)
- [ ] Bump `VERSION` to 0.26.0, `CHANGELOG.md`, ACs name their tests

## Spec

Criteria AC-DR1.1 to AC-DR6.2 in [SPEC-v0.26.0](SPEC-v0.26.0.md). The mock is in [mock1](../mocks/deck-round2/mock1.html).

## Risks

- More answers can mean more clutter. The budget check and the one-idea-per-slide rule guard it.
- The legend and trade-offs depend on two open PRs. The dependencies section says what moves if they slip.
- The Dec 7 date leaves little room for rounds. Reply to the open questions early.

## Acceptance

All AC-D criteria pass in the [traceability report](../../docs/traceability.md); the owner opens the deck and finds each answer.

## Evidence

Filled at release.
