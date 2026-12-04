---
type: Spec
title: SPEC v0.52.0 Incident report journey build
release: v0.52.0
version: 0.52.0
issue: 76
prd: PRD-v0.52.0.md
status: draft
---
# SPEC v0.52.0: Incident report journey build

**Issue:** [#76](https://github.com/murilobellatini/oncall-agent/issues/76) | **Version:** 0.52.0 | **PRD:** [PRD-v0.52.0](PRD-v0.52.0.md)

Recommended model: Sonnet for the build (templates and tests are mechanical once the contract is approved); Opus only if the severity rule or the browser tests fight back.

Every run, solved or not, yields a chat message, a report and a follow-up issue linked to each other, plus an email. All four are rendered by code from the report fields, with the [approved mock](../../docs/site/mocks/journey/index.html) as the template. Ids: `AC-J` plus the id in the issue (AC-W1 is AC-JW1, A1 is AC-JA1). Format: `**AC-id** text. *Test: `file`*`.

## Test strategy

- Unit tests with `ScriptedLLM` and the four committed sample runs; no network, no key, no cost. One parametrised test walks every case (`docs/sample-runs/` plus `scenarios()`), so a new scenario is covered with no test edit.
- Chat, GitHub, PagerDuty and mail are stubs (`FakeSlack`, `FakeGitHub`, `FakePager`, `FakeMail`) that record the call; nothing leaves the machine.
- A made-up scenario with other words proves the templates hold no scenario text.
- Browser tests (Playwright, already in `requirements-dev.txt`) run in the CI job `journey` only and skip when no browser is installed; a plain CSS check runs everywhere.
- Edge cases: resolved run, old report without the new fields, a run with no blocker, a text one character over its limit, timestamps going backwards, an action with no reasoning before it.
- The look is checked by the owner on the Pi links.

## Contract proposal

Breaking for the saved report (`schema_version` 2 to 3, minor bump, pre-1.0). Proposed before any code, owner approves with the spec.

| Field | Written by | Rule |
|---|---|---|
| `severity` | model proposes, harness clamps | Low, Medium, High, Critical. Escalated is at least High; resolved is at most Medium; Critical needs 2 or more services alerting with no verified mitigation, or data loss |
| `do_now` | model, 100 characters at most | One line; harness fills it from the first P1 follow-up when empty |
| `why_human` | model, 200 characters at most | Shown only when paged |
| `next_update` | harness | Detection plus 30 minutes when paged, none when resolved |
| `blocker` | harness | The outcome of the last failed action and its tool (for example the pipeline lock); none when no action failed |
| `steps[].at` | harness | UTC time from the simulated clock, to the second; shown as an offset from detection, `+0:12` |

- Old reports load with the fields empty (`from_dict` already ignores unknowns); the page then hides what it cannot show and never guesses.
- Not changed: every existing field, `timeline`, `actions`, `escalation`, `meta`.
- Sample runs are regenerated once to schema 3 (see Risks).

## Acceptance criteria

### JS Schema and clock
- **AC-JS1** Given a run, when the report is saved, then `schema_version` is 3 and it holds `severity`, `do_now`, `why_human`, `next_update`, `blocker`. *Test: `unit/test_journey_schema`*
- **AC-JS2** Given the model proposes Low for an escalated run, when finalised, then the harness raises it to High; given Critical for a resolved run, it lowers it to Medium. *Test: `unit/test_journey_schema`*
- **AC-JS3** Given a schema 2 report, when loaded and rendered, then it loads without error and the page omits severity, do-now, next update and blocker instead of inventing them. *Test: `unit/test_journey_schema`*
- **AC-JS4** Given a run whose last action failed, when finalised, then `blocker` names that outcome and tool; given none failed, `blocker` is empty. *Test: `unit/test_journey_schema`*

### JA Assignment items
- **AC-JA1** Given a run, when it ends, then the final `IncidentReport` is printed. *Test: `unit/test_journey_assignment`*
- **AC-JA2** Given a report, when read, then the root cause holds service, version, category and confidence. *Test: `unit/test_journey_assignment`*
- **AC-JA3** Given a run with actions, when rendered, then every action and its result appears. *Test: `unit/test_journey_assignment`*
- **AC-JA4** Given a run, when it is resolved, then nobody is paged; when it is not, then it is escalated with `why_human`. *Test: `unit/test_journey_assignment`*
- **AC-JA5** Given a run, when rendered, then each step shows its reasoning and its decision. *Test: `unit/test_journey_assignment`*
- **AC-JA6** Given the schema, when `docs/reference/report-schema.md` is read, then it explains why each field is there, and a test fails if a field is missing. The slide is [#89](https://github.com/murilobellatini/oncall-agent/issues/89). *Test: `unit/test_journey_assignment`*
- **AC-JA7** Given the example (v2.3.1 deployed 03:11, alerts 03:14), when run, then the report names that version, deploy time and alert time. *Test: `unit/test_journey_assignment`*
- **AC-JA8** Given a page, when read, then stub values carry one footer line "Simulated environment" naming what is simulated (tools, chat, issue, page, mail) and what is real (LLM calls, unless offline). *Test: `unit/test_journey_assignment`*
- **AC-JA9** Given no API key, when `dev.sh journey --offline` runs, then every case still produces the full journey. *Test: `unit/test_journey_assignment`*

### JG Generated, not hand-written
- **AC-JG1** Given a made-up scenario with other words, when rendered, then chat, report, issue and email show its words and none of the sample's; the templates hold no scenario text. *Test: `unit/test_journey_templates`*
- **AC-JG2** Given the templates, when scanned, then every placeholder maps to a schema field, and a test fails if a page needs a value the schema does not hold. *Test: `unit/test_journey_templates`*
- **AC-JG3** Given a resolved run, when rendered, then status is Resolved, no human is paged, the issue is still created and the report links it. *Test: `unit/test_journey_templates`*
- **AC-JG4** Given an escalated run, when rendered, then the top card shows status, severity word, root cause, who is paged, do this now, quick links and next update. *Test: `unit/test_journey_templates`*
- **AC-JG5** Given a new scenario added only in `scenarios.py`, when `dev.sh journey` runs, then it gets all four outputs with no template edit, and `dev.sh scenarios` explains how ([#91](https://github.com/murilobellatini/oncall-agent/issues/91)). *Test: `unit/test_journey_templates`*

- **AC-JG6** Given `docs/run-it-yourself.md`, when read, then it shows `dev.sh journey` (all cases, `--publish`, one case or a new scenario, `--live`, `--help`), the sample output and what the chat message, report, issue and email look like. *Test: `unit/test_dev_guide`*

### JC Chat message
- **AC-JC1** Given a run, when it starts, then one chat message is posted with the alert, and edited (never reposted) as each step finishes. *Test: `unit/test_journey_chat`*
- **AC-JC2** Given the end of a run, when the message is final, then it shows fixed or not fixed, root cause, who is paged, do this now, and buttons for report, issue and page. *Test: `unit/test_journey_chat`*

### JR Report, links and issue
- **AC-JR1** Given a report, when rendered, then there is one standalone HTML file with no network call and one Markdown view, both only from report fields, with the deck colours of `palette.py`. *Test: `unit/test_journey_templates`*
- **AC-JR2** Given a link on the page, when opened, then simulated info shows in a closable panel; given no data, then no link is drawn. *Test: `unit/test_journey_templates`*
- **AC-JR3** Given the three outputs, when read, then chat, report and issue each link the other two and every link resolves. *Test: `unit/test_journey_links`*
- **AC-JR4** Given a run, when finished, then a follow-up issue exists, solved or not, created through `FakeGitHub`. *Test: `unit/test_journey_links`*
- **AC-JR5** Given the report, when read, then competitors and the ADR are not named in it. *Test: `unit/test_journey_templates`*

### JW Writing style
- **AC-JW1** Given the report text fields, when over their limit, then the test fails. Limits: what happened 280 characters, what the agent did 280, why a human is needed 200, each next step 100 with at most 5, do-now 100. One module holds them. *Test: `unit/test_journey_writing`*
- **AC-JW2** Given the follow-up issue, when built, then the title is at most 6 words, then a lead paragraph, then a checklist of next steps with links. *Test: `unit/test_journey_writing`*
- **AC-JW3** Given the email, when built, then a subject of 60 characters at most, a lead paragraph, 3 bullets at most, and the report link last. *Test: `unit/test_journey_writing`*
- **AC-JW4** Given the agent prompt, when read, then it states the short-style rule and the limits; the test fails if either is removed. *Test: `unit/test_journey_writing`*
- **AC-JW5** Given the issue, when built, then "What happened" and its description follow the same style: lead paragraph, no filler words from a fixed list. *Test: `unit/test_journey_writing`*

### JO Order of steps
- **AC-JO1** Given any step event (reasoning, action, observation, guard decision), when recorded, then the harness sets `at`, never the model, in UTC from the simulated clock. *Test: `unit/test_journey_order`*
- **AC-JO2** Given a report, when rendered, then steps are sorted by `at`, and within a step reasoning comes before action before observation. *Test: `unit/test_journey_order`*
- **AC-JO3** Given timestamps that go backwards, an action with no reasoning before it, or an observation with no action before it, then the check fails; it runs on every case. *Test: `unit/test_journey_order`*
- **AC-JO4** Given the report and the issue, when compared, then they show the same order and the same offsets. *Test: `unit/test_journey_order`*

### JL Layout
- **AC-JL1** Given the steps list, when scrolled, then the legend stays pinned at its top (sticky) and visible. *Test: `unit/test_journey_browser`*
- **AC-JL2** Given the page, when measured, then all blocks share one column width and equal left and right edges. *Test: `unit/test_journey_browser`*

### JK Command and Pi
- **AC-JK1** Given `dev.sh journey`, when run, then it renders every case (committed samples and `scenarios()`) into `build/journey/<case>/` with chat, report (HTML and Markdown), issue and email. *Test: `unit/test_journey_cli`*
- **AC-JK2** Given `dev.sh journey <case> --live`, when run with a key, then a case not in the samples runs the real model and gets its own outputs; without a key it stops with the free-key link. *Test: `unit/test_journey_cli`*
- **AC-JK3** Given `--help`, when printed, then it explains how to run other cases, and every run ends with the hint `run another case: scripts/dev.sh journey <case> [--live]`. *Test: `unit/test_journey_cli`*
- **AC-JK4** Given `--publish`, when run, then it calls `scripts/publish_pi.sh` (no sudo, as in [SPEC v0.44.0](https://github.com/murilobellatini/oncall-agent/blob/docs/spec-readable-scripts/specs/releases/SPEC-v0.44.0.md)), copies `build/journey/` next to the mock, and prints the final link of each report on stdout. *Test: `unit/test_journey_cli`*
- **AC-JK5** Given `--publish --dry-run`, when run, then it stages, prints the links it would publish and publishes nothing. *Test: `unit/test_journey_cli`*

### JI CI
- **AC-JI1** Given the CI job `journey`, when it runs on a PR, then it renders every committed sample and every scenario and fails on any broken case. *Test: `unit/test_journey_ci`*
- **AC-JI2** Given a case, when checked, then A1 to A9, AC-JW1 to JW5, AC-JO3 and every link are verified, and a failing case names its id. *Test: `unit/test_journey_ci`*
- **AC-JI3** Given a scenario that breaks a rule (a step with no reasoning), when checked, then CI fails. *Test: `unit/test_journey_ci`*

### JD Deck hand-off
- **AC-JD1** Given the finished build, when read, then the PR comment on [#89](https://github.com/murilobellatini/oncall-agent/issues/89) lists the Pi links, the command and the schema doc, and the slide stays inside the budget. *Test: `unit/test_slides_digestible`*

## Tasks

Waves run in order; inside a wave the items are independent (own worktree each).

- [x] Wave 1: tests first, in parallel
  - [x] Schema fields, `schema_version` 3, clamp rules, harness timestamps on steps (JS, JO1)
  - [x] `report/limits.py` and the writing rule in the prompt (JW1, JW4)
- [x] Wave 2: templates, in parallel (each from the mock)
  - [x] Report page and Markdown, resolved variant, panels (JG, JR, JO2 to JO4, JL)
  - [x] Chat message and `FakeSlack` (JC)
  - [x] Issue and `FakeGitHub` (JR3, JR4, JW2, JW5)
  - [x] Email and `FakeMail` (JW3)
- [x] Wave 3: in parallel
  - [x] `dev.sh journey` and `--help`, `--live`, `--publish` (JK; uses sudo-free `publish_pi.sh` of #91)
  - [x] CI job `journey` and the shared case checks (JI, JA)
- [x] Wave 4
  - [x] Browser tests in CI (JL)
  - [x] `docs/reference/report-schema.md`, comment on #89 with links (JA6, JD1)
- [x] Regenerate the sample runs to schema 3
- [x] Bump `VERSION` to 0.52.0, `CHANGELOG.md`, AC names its test

## Risks

- **Sample runs** hold schema 2 and real-model text. Regenerating offline is free but the text becomes scripted; one real run each costs cents. Owner picks (see report).
- **Severity** is a judgment; the clamp keeps it honest, but Critical on rules is a guess for cases beyond the four.
- **Browser tests** add a Chromium download to one CI job; the CSS check covers the rest if it is flaky.
- **Overlap** with [SPEC v0.38.0](https://github.com/murilobellatini/oncall-agent/blob/docs/adr-journey/specs/releases/SPEC-v0.38.0.md) (ADR and mock, `Refs #76`): ids differ (AC-J1.x vs AC-J<letter>); only the `Closes #76` pair is this one. `publish_pi.sh` is edited by #84 and #91: merge in order #91, #84, this.

## Mock

The approved clickable mock is the template: `docs/site/mocks/journey/` in draft [PR #84](https://github.com/murilobellatini/oncall-agent/pull/84) (`index.html` chat, `report.html`, `issue.html`, `notify.html`). Sample of the command:

```text
$ scripts/dev.sh journey --publish
== journey
  ok      clean            RESOLVED   Low       https://muriloapps.dpdns.org/downloads/oncall-agent/journey/clean/report.html
  ok      rollback_fails   ESCALATED  Critical  https://muriloapps.dpdns.org/downloads/oncall-agent/journey/rollback_fails/report.html
  ok      injection        ESCALATED  High      https://muriloapps.dpdns.org/downloads/oncall-agent/journey/injection/report.html
  ok      flaky_tools      RESOLVED   Medium    https://muriloapps.dpdns.org/downloads/oncall-agent/journey/flaky_tools/report.html
4 cases: 4 ok, 0 failed
run another case: scripts/dev.sh journey <case> [--live]   (--help explains how to add one)
```
