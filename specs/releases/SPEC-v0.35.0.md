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

- All unit tests, no network, no cost: they read `docs/site/deck.html`, `docs/site/deck.js` and `docs/site/deck-data.js` in `tests/unit/test_answer_deck.py`.
- Failure paths: a missing link, an unlabelled arrow, a slide over budget, a legend colour with no data behind it each fail a test.
- Diagram text is checked in the SVG source from `scripts/make_diagrams.py`; looks are checked by hand with a screenshot at close.

## Acceptance criteria

### DR1 Slide one
- **AC-DR1.1** Given the first slide, when read, then it says what was asked and what was built, and links `src/incident_agent/core`, `tools` and `safety`. *Test: `unit/test_answer_deck`*
- **AC-DR1.2** Given every repo link in the deck, when checked, then each target exists. *Test: `unit/test_answer_deck`*

### DR2 One answer per question
- **AC-DR2.1** Given the deck, when read, then each of 5 questions (reasoning loop and why, assumptions, trade-offs and why, report and why, safety rules) has exactly one slide with a short answer and a link. *Test: `unit/test_answer_deck`*
- **AC-DR2.2** Given the safety slide, when read, then it names the rules `policy.py` enforces and links the file. *Test: `unit/test_answer_deck`*
- **AC-DR2.3** Given the assumptions slide, when read, then it names the assumptions on tools, alerts and the system. *Test: `unit/test_answer_deck`*
- **AC-DR2.4** Given every slide, when checked, then it is inside the budget. *Test: `unit/test_slides_digestible`*

### DR3 Tools and sim
- **AC-DR3.1** Given the tools diagram, when read, then it shows read tools, action tools and the sim endpoints, and which call which, each arrow labelled. *Test: `unit/test_answer_deck`*
- **AC-DR3.2** Given the diagram, when its links are checked, then `read_tools.py`, `action_tools.py` and `sim/world.py` are linked. *Test: `unit/test_answer_deck`*

### DR4 C4 and the person paged
- **AC-DR4.1** Given the C4 diagram, when read, then every arrow has a label and every box names its resource. *Test: `unit/test_answer_deck`*
- **AC-DR4.2** Given the C4 diagram, when read, then it shows the person paged, who triggers the page (the code, not the report), and how the code checks it. *Test: `unit/test_answer_deck`*
- **AC-DR4.3** Given the architecture slide, when read, then, in a note right next to the diagram, it says the agent runs nightly at 03:14 UTC via GitHub Actions, not 24/7, and that 24/7 needs an alert trigger or a 30 minute scan. *Test: `unit/test_answer_deck`*
- **AC-DR4.4** Given the architecture slide, when read, then it also shows a C4 deployment diagram with a title that names the environment, nested deployment nodes, each container instance inside its node, and a legend for the shapes. *Test: `unit/test_answer_deck`*
- **AC-DR4.5** Given the deployment diagram, when its text is checked, then the nightly environment shows a GitHub Actions runner (`ubuntu-latest`, Python 3.12) running `run.py`, one instance per scenario, and the manual environment shows the dev machine running `run.py` with its `.env`. *Test: `unit/test_answer_deck`*
- **AC-DR4.6** Given the deployment diagram, when read, then Gemini API is an outside system, the on-call person is outside the nodes, and every arrow is labelled with what flows and over which protocol (HTTPS). *Test: `unit/test_answer_deck`*
- **AC-DR4.7** Given the deployment diagram, when compared with `.github/workflows/nightly-run.yml` and `run.py`, then every runner, secret name (`GEMINI_API_KEY`) and scenario named exists there. A name that is not there fails. *Test: `unit/test_answer_deck`*
- **AC-DR4.8** Given the person paged, when read, then the slide says the recipient is simulated (no real on-call person exists; `page_oncall` writes a record to the sim world) and that the page delivers the incident report to them. *Test: `unit/test_answer_deck`*
- **AC-DR4.9** Given the deployment diagram, when read, then its title says "example of today's setup", a note says that in reality the agent would run on a trigger, on events (alerts) or on a recurring scan, and a one-line note says arc42 is a free template for documenting software architecture, with a link to arc42 section 7. *Test: `unit/test_answer_deck`*
- **AC-DR4.10** Given a paged run, when its report is checked, then it holds what the recipient needs to act: `summary`, `status`, `root_cause`, `evidence`, `actions` (what the agent already did), `ruled_out`, `residual_risk`, `follow_ups` and `escalation` (why and to whom), none empty for the escalated scenarios. *Test: `unit/test_answer_deck`*

### DR5 Run view legend
- **AC-DR5.1** Given the run view, when opened, then one legend shows the 4 step types and 3 categories with their colours, and nothing else. *Test: `unit/test_answer_deck`*
- **AC-DR5.4** Given the run view, when opened, then the legend is one single-line compact strip (a few coloured dots, one or two words each), placed inline and not as a block above the log, readable at normal size. *Test: `unit/test_answer_deck`*
- **AC-DR5.5** Given the colour rule, when the report, the step strip and the legend are read, then each uses the same meaning: red for failures and denied actions, amber for guard decisions, green for success and resolved, blue for reasoning, grey for plain observations. *Test: `unit/test_answer_deck`*
- **AC-DR5.6** Given the strip, report and legend, when their colour values are compared, then each meaning maps to one colour value shared by all three (one source, no copy). *Test: `unit/test_answer_deck`*
- **AC-DR5.7** Given the legend, when its red-ring sample is compared with the real rings, then it is the same red ring on the same purple action circle (today it is drawn on blue). *Test: `unit/test_answer_deck`*
- **AC-DR5.8** Given failures and denied actions in a run, when the strip and report are read, then they stand out against the other colours (a visible contrast check of red against the dark background and the neighbouring colours). *Test: `unit/test_answer_deck`*
- **AC-DR5.2** Given the legend, when its colours are compared with the data, then each comes from `type` or `category`, none from a tool name. *Test: `unit/test_answer_deck`*
- **AC-DR5.3** Given the old run view, when compared with the new one, then every piece of information is still reachable. *Test: `unit/test_answer_deck`*

### DR6 Trade-offs
- **AC-DR6.1** Given the trade-offs slide, when read, then it names each choice with its cost and links its ADR. *Test: `unit/test_answer_deck`*
- **AC-DR6.2** Given the ADR links, when checked, then each file exists in `docs/adr/`. *Test: `unit/test_answer_deck`*

### DR7 Shipped since
- **AC-DR7.1** Given the deck, when read, then one slide links the ways of working diagram (`docs/assets/diagrams/ways-of-working.svg`) in one line. *Test: `unit/test_answer_deck`*
- **AC-DR7.2** Given the first slide or the proof slide, when read, then it links `docs/run-it-yourself.md` for running the agent. *Test: `unit/test_answer_deck`*
- **AC-DR7.3** Given the deck footer, when read, then it shows the current `VERSION` and links the GitHub releases page, where the tags now exist. *Test: `unit/test_answer_deck`*
- **AC-DR7.4** Given the run view colours, when compared with the v0.34.0 report, then they are the same colour values (see AC-DR5.6). *Test: `unit/test_answer_deck`*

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
