---
type: Spec
title: SPEC v0.63.0 One report page
release: v0.63.0
version: 0.63.0
issue: 107
prd: PRD-v0.63.0.md
status: draft
---
# SPEC v0.63.0: One report page

**Issue:** [#107](https://github.com/murilobellatini/oncall-agent/issues/107) | **Version:** 0.63.0 | **PRD:** [PRD-v0.63.0](PRD-v0.63.0.md)

Recommended model: Sonnet (templates and tests; A1 to A9 are checked by code).

## Design

The journey page (`journey/page.py`) is the only renderer. `build_case` returns one file, `report.html`, plus the issue Markdown and email text the stubs recorded (kept in memory, shown on the page, never written). The plain-text `render()` stays the log; the JSON schema does not change.

**Deleted (13 files)**
- `src/incident_agent/report/`: `web.py`, `markdown.py`, `view.py`, `css.py`, `icons.py`, `export.py`, `page.py`, `glance.py`
- `src/incident_agent/journey/`: `markdown.py` (`report.md`), `assets/index.css`, `assets/issue.css`, `assets/notify.css`
- `tests/unit/test_visual_report.py` (its palette and escaping checks move to `test_one_report.py`)

**Merged**
- `journey/chat.py`, `issue.py`, `mail.py`: `render_chat`, `render_issue`, `render_mail` become `chat_section`, `issue_section`, `mail_section` (fragments, no document); the data functions stay
- `index.css`, `issue.css` and `notify.css` into `assets/report.css`; `shared.stepper` into a tab bar
- `glance.words`, `unit`, `metric_label` into `journey/facts.py` (the only survivors of `glance.py`)
- `export.save_report` into `journey/build.py` as `write_case`, used by `journey/cli.py` and `run.py`

**Changed**
- `journey/page.py` (tab bar, four sections, no `index.html`, `issue.html`, `notify.html` links), `shared.py`, `panels.py` (the pager panel opens the Email tab), `build.py`, `checks.py`, `cli.py` (help text, writes `report.html` and `report.json` only)
- `core/agent.py` (no page card), `run.py` (saves `report.json` and `report.html` in the run folder), `scripts/dev.sh` help, `scripts/publish_pi.sh` only if it names a deleted file
- Docs: `README.md`, `docs/guide.md`, `docs/run-it-yourself.md`, `docs/reference/report-schema.md` (one page, tabs), ADR 0014 note
- Tests: `test_journey_cli`, `_links`, `_templates`, `_chat`, `_order`, `_assignment`, `_browser`, `test_dev_guide`, `test_world` (no card), new `test_one_report`

**Kept as is:** `report/schema.py`, `limits.py`, `render.py`, `steps.py`, `term.py`, `palette.py`; `journey/facts.py`, `cases.py`, `fakes.py`, `panels.py`; the sample runs.

## Test strategy

Fakes only: `ScriptedLLM`, the journey stubs and the committed samples, no network, no cost. `unit/test_one_report` builds every case and reads the page as text; the journey tests keep their names where their subject stays.

## Acceptance criteria

### OR One page
- **AC-OR1** Given any case, when built, then the only file is `report.html`, and the CLI folder holds exactly `report.html` and `report.json`. *Test: `unit/test_one_report`, `unit/test_journey_cli`*
- **AC-OR2** Given the page, when read, then it holds the sections `chat`, `report`, `issue` and `email` in this order, each linked from a tab, all readable without script. *Test: `unit/test_one_report`*
- **AC-OR3** Given a report with changed fields, when rendered, then each new value shows in the section that owns it, and no section holds sample text. *Test: `unit/test_one_report`, `unit/test_journey_templates`*
- **AC-OR4** Given the repo, when searched, then the 8 deleted report modules, `journey/markdown.py` and `render_chat`, `render_issue`, `render_mail` appear nowhere in `src`, `scripts`, `tests` or `run.py`, and the page card is gone from `world.pages`. *Test: `unit/test_one_report`, `unit/test_world`*
- **AC-OR5** Given the schema, when serialised, then `IncidentReport` keeps its fields and `to_dict` round-trips the old fixture; `render()` still prints the plain-text report. *Test: `unit/test_one_report`, `unit/test_report`*
- **AC-OR6** Given a published case, when linked, then the path is `journey/<case>/report.html` and no link on the page points to a sibling file, only to `#` anchors or `sim://`. *Test: `unit/test_one_report`, `unit/test_journey_links`*
- **AC-OR7** Given README, guide, run-it-yourself, `dev.sh` and the CLI help, when read, then each names `report.html` as the report and none names `index.html`, `issue.html`, `notify.html` or `report.md`. *Test: `unit/test_one_report`, `unit/test_dev_guide`*
- **AC-OR8** Given `run.py` with the offline script, when run, then the run folder holds `report.json` and a `report.html` equal to the journey page of the same report. *Test: `unit/test_one_report`*
- **AC-OR9** Given every case, when checked, then `case_problems` is empty (A1 to A9, limits, order), a broken `#anchor` or a missing section is reported, and a report without data omits its tab content instead of inventing it. *Test: `unit/test_journey_assignment`, `unit/test_one_report`*
- **AC-OR10** Given the code, when scanned, then files stay near 300 lines and methods under 70, nesting at most 2, every function has a docstring. *Test: `unit/test_repo_hygiene`, `unit/test_check_nesting`, `unit/test_check_docstrings`*

## Mock

The one page, `journey/<case>/report.html` (same look as today's report; chat, issue and email moved in as tabs):

```
+--------------------------------------------------------------+
| OnCall Agent   Incident report        [Chat][Report][Issue][Email]   <- tabs, anchors #chat #report #issue #email
+--------------------------------------------------------------+
| #report (open by default)                                    |
|  Top card: status, severity, root cause, who is paged,       |
|            do this now, quick links (panels), next update    |
|  What happened                                               |
|  What the agent did   (one dot per action, outcome chip)     |
|  Why a human is needed (only when paged)                     |
|  Next steps           (priority, owner, link)                |
|  > Trigger and N steps (folded, legend, every step)          |
+--------------------------------------------------------------+
| #chat   alert in channel, one agent post edited per step,    |
|         final card (root cause, paged, do this now)          |
| #issue  follow-up issue: title, labels, lead, checklist,     |
|         step log; the Markdown in a copy block               |
| #email  the page to the team and the email (subject, lead,   |
|         up to 3 bullets), plain text in a copy block         |
+--------------------------------------------------------------+
| Simulated environment: tools, chat, issue, page and mail     |
| are stubs. LLM calls are real / the model is a script.       |
+--------------------------------------------------------------+
side panel (dashboard, release, blocker, page) opens over any tab
```

Without script all four sections stack in this order. Mock of today's pages: [rollback_fails report](https://muriloapps.dpdns.org/downloads/oncall-agent/journey/rollback_fails/report.html).

## Risks

- The deck, built in [#110](https://github.com/murilobellatini/oncall-agent/issues/110), must link only `report.html`; the old deck links `index.html` and `issue.html`, so this card merges after it (plan step 4).
- Pi folders may keep old `index.html` files until the next publish; the publish script mirrors, so a publish clears them.
- Merging four pages makes one big file: tabs share one stylesheet, so size stays near the report page plus the three small views.
- A1 to A9 read the page text; moving text between sections must keep every checked string on `report.html`.
- `specs/SPEC.md` is at its 60 line cap; this card merges two traceability rows to fit its row, like the open spec PRs, so expect a trivial rebase conflict there.

## Tasks

- [ ] Tests first
- [ ] Code
- [ ] Bump `VERSION`, `CHANGELOG.md`, ACs name their tests
