---
type: Spec
title: SPEC v0.35.0 Deck round 2
release: v0.35.0
version: 0.35.0
issue: 61
prd: PRD-v0.35.0.md
status: done
---
# SPEC v0.35.0: Deck round 2

**Issue:** [#61](https://github.com/murilobellatini/oncall-agent/issues/61) | **Version:** 0.35.0 | **PRD:** [PRD-v0.35.0](PRD-v0.35.0.md)

The deck answers the brief, one short place per question, details behind a link. Format: `**AC-id** text. *Test: `file`*`.

## Test strategy

- All unit tests, no network, no cost: they read `docs/deck.html`, `docs/deck.js` and `docs/deck-data.js` in `tests/unit/test_answer_deck.py`.
- Failure paths: a missing link, an unlabelled arrow, a slide over budget, a legend colour with no data behind it each fail a test.
- Diagram text is checked in the SVG source from `scripts/make_diagrams.py`; looks are checked by hand with a screenshot at close.

## Acceptance criteria

### DR1 Slide one
- **AC-DR1.1** *Test: `unit/test_answer_deck::test_slide_one_says_what_was_asked_and_built_and_links_the_code`*
- **AC-DR1.2** *Test: `unit/test_answer_deck::test_every_repo_link_in_the_deck_still_exists`*

### DR2 One answer per question
- **AC-DR2.1** *Test: `unit/test_answer_deck::test_each_question_has_exactly_one_slide_with_a_link`*
- **AC-DR2.2** *Test: `unit/test_answer_deck::test_safety_slide_names_the_rules_policy_enforces`*
- **AC-DR2.3** *Test: `unit/test_answer_deck::test_assumptions_name_tools_alerts_and_the_system`*
- **AC-DR2.4** *Test: `unit/test_slides_digestible::test_deck_slide_one_links_the_guide_inside_the_budget`*

### DR3 Tools and sim
- **AC-DR3.1** *Test: `unit/test_answer_deck::test_tools_diagram_shows_read_action_and_sim_with_labelled_arrows`*
- **AC-DR3.2** *Test: `unit/test_answer_deck::test_every_repo_link_in_the_deck_still_exists`*

### DR4 C4 and the person paged
- **AC-DR4.1** *Test: `unit/test_answer_deck::test_c4_has_labelled_arrows_and_names_every_resource`*
- **AC-DR4.2** *Test: `unit/test_answer_deck::test_c4_shows_the_person_paged_and_who_triggers_the_page`*
- **AC-DR4.3** *Test: `unit/test_answer_deck::test_architecture_slide_notes_nightly_not_24_7`*
- **AC-DR4.4** *Test: `unit/test_answer_deck::test_deployment_diagram_has_title_nested_nodes_instances_and_legend`*
- **AC-DR4.5** *Test: `unit/test_answer_deck::test_deployment_shows_the_runner_and_the_dev_machine`*
- **AC-DR4.6** *Test: `unit/test_answer_deck::test_deployment_puts_gemini_and_the_person_outside_and_labels_https`*
- **AC-DR4.7** *Test: `unit/test_answer_deck::test_deployment_names_exist_in_the_workflow_and_a_wrong_name_fails`*
- **AC-DR4.8** *Test: `unit/test_answer_deck::test_the_person_paged_is_simulated_and_gets_the_report`*
- **AC-DR4.9** *Test: `unit/test_answer_deck::test_deployment_says_example_trigger_and_arc42`*
- **AC-DR4.10** *Test: `unit/test_answer_deck::test_a_paged_run_report_holds_what_the_recipient_needs`*

### DR5 Run view legend
- **AC-DR5.1** *Test: `unit/test_answer_deck::test_run_legend_is_one_compact_strip_of_types_and_categories`*
- **AC-DR5.4** *Test: `unit/test_answer_deck::test_run_legend_is_one_compact_strip_of_types_and_categories`*
- **AC-DR5.5** *Test: `unit/test_answer_deck::test_colours_have_one_meaning_and_one_source`*
- **AC-DR5.6** *Test: `unit/test_answer_deck::test_colours_have_one_meaning_and_one_source`*
- **AC-DR5.7** *Test: `unit/test_answer_deck::test_legend_ring_is_the_real_ring_on_the_purple_action_circle`*
- **AC-DR5.8** *Test: `unit/test_answer_deck::test_failures_stand_out_against_the_background_and_the_neighbours`*
- **AC-DR5.2** *Test: `unit/test_answer_deck::test_run_legend_is_one_compact_strip_of_types_and_categories`*
- **AC-DR5.3** *Test: `unit/test_answer_deck::test_old_run_view_information_is_still_reachable`*

### DR6 Trade-offs
- **AC-DR6.1** *Test: `unit/test_answer_deck::test_tradeoffs_name_each_choice_with_its_cost_and_link_its_adr`*
- **AC-DR6.2** *Test: `unit/test_answer_deck::test_tradeoffs_name_each_choice_with_its_cost_and_link_its_adr`*

### DR7 Shipped since
- **AC-DR7.1** *Test: `unit/test_answer_deck::test_deck_links_ways_diagram_run_guide_and_releases_and_shows_the_version`*
- **AC-DR7.2** *Test: `unit/test_answer_deck::test_deck_links_ways_diagram_run_guide_and_releases_and_shows_the_version`*
- **AC-DR7.3** *Test: `unit/test_answer_deck::test_deck_links_ways_diagram_run_guide_and_releases_and_shows_the_version`*
- **AC-DR7.4** *Test: `unit/test_answer_deck::test_colours_have_one_meaning_and_one_source`*

## Tasks

- [x] Tests first: new cases in `tests/unit/test_answer_deck.py`
- [x] Slide one, loop, assumptions, report and safety slides
- [x] Tools and sim diagram, C4 container diagram, C4 deployment diagram (`scripts/make_diagrams.py`)
- [x] Run view compact legend strip, trade-offs ADR links, links to ways diagram, run guide, releases
- [x] Bump `VERSION` to 0.35.0, `CHANGELOG.md`, ACs name their tests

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

See [mock1](../mocks/deck-round2/mock1.html): slide one, the C4 container sketch with labelled arrows and the person paged, the deployment sketch, and the legend. A sketch, not the final look.

### (b2) Standard for the resource view

**Recommendation:** C4 container diagram (what the parts are) plus a small C4 deployment diagram (what runs them), titled as an example of today's setup. One reason: the deck already uses C4, and the C4 [deployment diagram](https://c4model.com/diagrams/deployment) is built on the UML deployment diagram and maps the containers of the [container diagram](https://c4model.com/diagrams/container) to nodes in one environment, so the two views share names. We give up arc42 completeness (no full deployment chapter, no quality or mapping tables) and strict UML notation (no artifacts or `deploy` arrows).

| Option | Fit | Cost |
|---|---|---|
| C4 container plus deployment | same notation as the deck, one environment per diagram | one extra small diagram |
| [arc42 deployment view](https://docs.arc42.org/section-7/) | a document chapter, with a mapping table, one copy per environment | too heavy for a slide, also suggests UML |
| [UML deployment diagram](https://en.wikipedia.org/wiki/Deployment_diagram) | the base notation: devices, execution environments, artifacts | more symbols than a newcomer needs in 10 seconds |

**Facts checked in the repo** (the diagram may only say this):

- Nightly: [nightly-run.yml](../../.github/workflows/nightly-run.yml) runs on `ubuntu-latest`, Python 3.12, cron `14 3 * * *` and manual dispatch, one job per scenario (`clean`, `rollback_fails`, `injection`, `flaky_tools`), `python run.py --scenario ...`, with secret `GEMINI_API_KEY`; the log and `runs/*.json` are kept as a workflow artifact.
- Manual: `python run.py` on the dev machine; `run.py` reads `.env` (never overriding real env vars).
- Outside: Gemini API, called from `llm/gemini.py` with `GEMINI_API_KEY`.
- The person paged: `page_oncall` in `tools/action_tools.py` only appends a `PD-41xx` record to the sim world. No real pager exists, so the person is drawn outside, as a simulated recipient.
- Tests run on a runner too (`ci.yml`), with no model; not drawn, to keep the slide small.

### (c) Overlap, one owner per file

- `deck.js` `kind()` and the legend: this release reads the fields #55 adds. It never infers from tool names.
- `docs/adr/`: this release only links the ADRs (#54 is merged), it never rewrites them.
- `make_diagrams.py`: only this release changes the C4 and adds the tools diagram.

## Open questions for you

Decided by the owner:

1. Deployment view: draw today's setup only (nightly GitHub Actions run and manual run), labelled "example of today's setup", plus a note that in reality the agent would run on a trigger, on events (alerts) or on a recurring scan. No extra sketch.
2. The person paged is a simulated recipient (no real on-call person exists). The page delivers the incident report to them.
3. C4 only, with a one-line plain note and an arc42 link (see AC-DR4.9).

4. Seven slides, Proof stays its own slide.
5. Build after the go. #54 and #55 are merged, so nothing blocks it.
6. The nightly note sits right next to the architecture diagram (AC-DR4.3).
7. The run legend is one small compact strip (AC-DR5.4).
