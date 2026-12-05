---
type: Spec
title: SPEC v0.65.0 Dataclasses and literals
release: v0.65.0
version: 0.65.0
issue: 106
prd: PRD-v0.65.0.md
status: draft
---
# SPEC v0.65.0: Dataclasses and literals

**Issue:** [#106](https://github.com/murilobellatini/oncall-agent/issues/106) | **Version:** 0.65.0 | **PRD:** [PRD-v0.65.0](PRD-v0.65.0.md)

Fixed words become `StrEnum` classes, known shapes become dataclasses, and a check keeps it so. A `StrEnum` equals its string and dumps as it, so the saved JSON does not change; `to_dict` and `from_dict` convert at the edge.

Recommended model: Sonnet (a large mechanical refactor with the contract pinned by a round-trip test; the design below is fixed).
Effort: about 2 days (1 for the types, 0.5 for the check, 0.5 for docstrings, README and tests).

This card lands last, after [#107](https://github.com/murilobellatini/oncall-agent/issues/107) (report folder shrinks) and [#108](https://github.com/murilobellatini/oncall-agent/issues/108) (scenarios as JSON). The audit below is of `main` plus those two; task 1 re-runs it with the checker in `--list` mode and the list wins over this table.

## Audit

Where a list of dicts, a dict of a known shape or a bare fixed word lives today, and what replaces it. `words.py` is the new `src/incident_agent/words.py`, the only place a fixed word is spelled.

| Place | Today | Becomes |
|---|---|---|
| `report/schema.py` `IncidentReport` | `status: str`, `severity: str`, `root_cause`, `escalation`, `meta` as `dict[str, Any]` | `status: Status`, `severity: Severity`, `RootCause`, `Escalation`, `Meta` dataclasses |
| `IncidentReport.evidence`, `ruled_out`, `follow_ups` | `list[dict]` | `list[Evidence]`, `list[RuledOut]`, `list[FollowUp]`; `FollowUp.priority: Priority` |
| `IncidentReport.timeline`, `core/agent.py` `self.timeline` | `list[dict]` of `time`, `event` | `list[Event]` |
| `IncidentReport.actions`, `agent._record_action` | `list[dict]`; `outcome.startswith("failed")` in 6 places | `list[Action]` with `Action.failed`; the JSON `outcome` string is kept |
| `IncidentReport.steps`, `report/steps.py` | `list[dict]`; `TYPES` and `CATEGORIES` dicts, `type: str` | `list[Step]`; `StepType`, `StepCategory` enums with a `label` |
| `IncidentReport.metrics`, `core/fields.py` `metrics()` | `list[dict]` | `list[AlertMetric]` |
| `core/fields.py` `schema3`, `root_cause` | dict in, dict out, `"RESOLVED"` and `"ESCALATED"` | take and return the dataclasses, use `Status` |
| `report/schema.py` `CATEGORIES`, `validate_agent_fields` | tuple of strings, dict checks | `RootCategory` enum; the model's args are parsed once by `Submitted.from_args`, which returns the problems or the dataclass |
| `safety/severity.py` `LEVELS`, `clamp_severity` | tuple, strings `"Critical"`, `"ESCALATED"` | `Severity` and `Status` |
| `safety/policy.py` `TEAMS`, `SEVERITIES` | sets of strings; a second, lowercase severity word list | `Team` enum and `PageSeverity` enum (the page tool keeps its lowercase values) |
| `safety/guardrails.py` | `args: dict`, tool names as strings, `dep["previous_version"]` | `ToolName` enum, `Deployment` fields |
| `core/agent.py` | `step_log`, `world.pages[0]["card"]`, `"guarded_action"`, `"guard_decision"`, `"failsafe"`, `"platform-oncall"`, `"high"`, verification dict, `tokens` dict | `StepType`, `StepCategory`, `Team`, `PageSeverity`, `Verification`, `Tokens` |
| `sim/data.py` `DEPLOYMENTS` | `list[dict[str, Any]]` | `tuple[Deployment, ...]`, frozen dataclass |
| `sim/data.py` `LOGS`, `INJECTION_LOG` | tuples of `(float, str, str, str)`, level as a string | `LogLine` dataclass, `Level` enum (WARN, ERROR, FATAL) |
| `sim/data.py` `SERIES`, `SLO`, `DEPENDS_ON` | dicts keyed by `(str, str)` tuples, service and metric as strings | `Service` and `Metric` enums, `Series(baseline, peak)`, `Slo` keyed by `SeriesKey` |
| `sim/world.py` | `pages: list[dict]`, `symptoms()` dict of dicts | `list[Page]`, `dict[SeriesKey, Symptom]` |
| `sim/scenarios.py` (after #108) | `name: str`, `fail_tools: dict[str, int]` | `Scenario` keeps `name: str` (any file may name one); the four defaults are `DEFAULT_SCENARIOS` in `words.py`; `fail_tools: dict[ToolName, int]` |
| `tools/read_tools.py`, `action_tools.py`, `registry.py` | returned dicts and `list[dict]`, `MUTATING` set of strings, runbook keys | returns stay dicts (they are the model's wire format); `ToolName` for names and `MUTATING`; `Runbook` enum for the keys |
| `llm/scripted.py` | `call()`, `report()` build dicts, `SCRIPTS` keyed by string | dicts stay (Gemini format); names, severity and priority come from `words.py`; `SCRIPTS` keyed by `DEFAULT_SCENARIOS` |
| `llm/gemini.py` | `RETRY_STATUS = (429, 500, 503)`, `HTTP {code}` strings | `RETRY_STATUS: frozenset[HTTPStatus]`; the request and response bodies stay dicts (wire format) |
| `journey/facts.py`, `chat.py`, `issue.py`, `page.py` | `what_agent_did`, `next_steps`, `event_rows`, `items`, `tasks` return `list[dict[str, str]]`; `kind` and `chip` as strings; `"fail"`, `"warn"`, `"ok"`, `"P1"` | `ActionItem`, `NextStep`, `EventRow`, `Task` dataclasses; `ItemKind` and `Priority` enums |
| `journey/fakes.py` | `posts`, `issues`, `pages`, `sent` as `list[dict]` | `Post`, `Issue`, `Notice`, `Mail` dataclasses |
| `report/palette.py`, `report/glance.py` (if #107 keeps them) | `step_meaning(step: dict)`, meaning words `"failure"`, `"success"`, `"guard"` | `Meaning` enum, takes a `Step` |
| `run.py` | `approver(name, args: dict)`, `--scenario` choices | `approver(name: ToolName, args: dict[str, Any])` with a docstring |
| Scripts that read the report (`make_deck.py`, `check_run.py`, `show_report.py`, `regen_samples.py`, `backfill_steps.py`) | `rep["status"]`, `r["meta"]` on raw JSON | `IncidentReport.from_dict`, attribute access |

**Stays as dicts, on purpose** (the checker allows these files, each with its reason): the Gemini request and response (`llm/gemini.py`), the function declarations (`tools/registry.py`, `SUBMIT_REPORT_SPEC`), tool return values, `to_dict` output and the CLI `--json` files. All are an outside format; they are parsed once at the edge.

## Design

- **`words.py`:** `Status`, `Severity`, `PageSeverity`, `Priority`, `Team`, `StepType`, `StepCategory`, `RootCategory`, `Meaning`, `Level`, `ToolName`, `Service`, `Metric`, `Runbook`, `ItemKind`, plus `DEFAULT_SCENARIOS`. All `StrEnum`; labels live next to the member.
- **Report parts:** one module `report/parts.py` for the small dataclasses; `schema.py` keeps `IncidentReport`, its `to_dict` (calls each part's `to_dict`, enums become their value) and `from_dict` (builds the parts; unknown keys dropped, missing ones defaulted, as today, so old samples still load).
- **Contract:** `to_dict()` of a loaded sample equals the file; schema 3 keys and their order stay. A new field is a new schema version, proposed first.
- **Enforcement:** `scripts/check_typed_shapes.py`, deterministic, standard library `ast`, no network. It fails (exit 1, `file:line: rule`):
  - **shape:** `list[dict[...]]` or `dict[str, Any]` in an annotation under `src/incident_agent/{core,safety,sim,tools,report,journey}` and `run.py`, unless the file is in its allowlist;
  - **word:** a string literal equal to a member of a fixed-word enum in `words.py` (read from the module, never copied), in a comparison, call, subscript, default or return, outside `words.py`, docstrings and the allowlist. A word that is also plain English (`read`, `action`) is checked only when compared with or passed as an enum-typed value, so `"read"` in prose passes;
  - **allowlist:** a dict in the script, `path: reason`, at most 8 entries; a stale entry fails.
- **Docstrings:** `check_docstrings.py` defaults to `src scripts tests run.py` and takes `--include-excluded`, on by default, which adds the ruff `extend-exclude` files (read from `ruff.toml`). `approver` and `main` in `run.py` get docstrings. Stub docstrings such as "Run." or "Check." are rewritten in plain words in the files this card touches.
- **README:** `src/README.md` lists the real folders (`core`, `llm`, `tools`, `safety`, `report`, `sim`, `journey`) with one line each, the new `words.py`, and the layer rule "dependencies point down".
- **Constitution:** one rule `Typed words and shapes` in Code, one map row; the file stays at 900 words or less by trimming Branching and the Docs bullets, not other rules.

## Test strategy

Fakes only, no network, no cost. The contract test loads the four files in `docs/sample-runs/`, `from_dict` then `to_dict`, and compares to the file text. The checker is tested on source strings in `tmp_path`, good and bad. Edge cases: an old report without steps or metrics, a status value the enum lacks (fails with the word, never a silent default), an enum in `asdict`, an unknown JSON key.

## Acceptance criteria

### DL Dataclasses and literals
- **AC-DL1** Given each fixed word of the audit, when read from `words.py`, then it is a `StrEnum` equal to today's string, and `json.dumps` of a member gives that string. *Test: `unit/test_words`*
- **AC-DL2** Given the four sample runs, when loaded with `from_dict` and saved with `to_dict`, then the JSON equals the committed file and a `run.py --offline` report has the same keys in the same order. *Test: `unit/test_report_contract`*
- **AC-DL3** Given an `IncidentReport`, when its parts are read, then `evidence`, `ruled_out`, `follow_ups`, `timeline`, `actions`, `steps` and `metrics` are lists of dataclasses and `root_cause`, `escalation` and `meta` are dataclasses. *Test: `unit/test_report_types`*
- **AC-DL4** Given an old report without `steps`, `metrics` or schema 3 fields, when loaded, then it loads with them empty, and a status outside `Status` raises `ValueError` naming it. *Test: `unit/test_report_types`*
- **AC-DL5** Given `sim/data.py`, when imported, then deployments, logs, series and SLOs are dataclasses keyed by `Service` and `Metric`, and the world, tools and guardrails return the same values as before for all four scenarios. *Test: `unit/test_sim_data`, `unit/test_world`, `unit/test_tools`, `unit/test_guardrails`*
- **AC-DL6** Given the four scenarios run with the scripted model, when the reports are compared with the committed samples, then status, severity, steps and actions are equal. *Test: `scenarios/test_scenarios`, `unit/test_report_contract`*
- **AC-DL7** Given source with a `list[dict[...]]` annotation in a typed layer, or a fixed word as a bare string, when checked, then the checker fails with `file:line: rule`; given an allowlisted file, the same source passes; given a stale allowlist entry, it fails. *Test: `unit/test_check_typed_shapes`*
- **AC-DL8** Given the repo, when the checker runs, then it passes, and CI and the pre-push hook run it with the docstring and nesting checks. *Test: `unit/test_check_typed_shapes`, `unit/test_hooks_verbose`*
- **AC-DL9** Given `run.py` and the files ruff excludes, when `check_docstrings.py` runs with no arguments, then it reads them and finds no missing docstring (`approver`, `main` included). *Test: `unit/test_check_docstrings`*
- **AC-DL10** Given `CONSTITUTION.md` and `src/README.md`, when read, then the rule appears once with a map row, the file is 900 words or less, and the README names every folder under `src/incident_agent/`. *Test: `unit/test_close_gate`, `unit/test_src_readme`*

## Mock

One conversion, the follow-up (the same shape is used for each row of the audit). Before, `core/fields.py`, `core/agent.py` and `journey/facts.py` each read the dict and spell the words:

```python
# core/fields.py
p1 = next((f["item"] for f in a.get("follow_ups", []) if f.get("priority") == "P1"), "")
# journey/facts.py
if r.blocker and first_p1 and f.get("priority") == "P1":
# core/agent.py
follow.append({"item": "Sanitise/escape logs; investigate source of injected log text",
               "owner": "security", "priority": "P2"})
```

After, one dataclass and one enum; a typo is an `AttributeError`, not a wrong report:

```python
# words.py
class Priority(StrEnum):
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"

# report/parts.py
@dataclass
class FollowUp:
    """One thing to do after the incident, with its owner and priority."""
    item: str
    owner: str
    priority: Priority

    def to_dict(self) -> dict[str, str]:
        return {"item": self.item, "owner": self.owner, "priority": str(self.priority)}

# core/fields.py, core/agent.py, journey/facts.py
p1 = next((f.item for f in follow_ups if f.priority is Priority.P1), "")
follow.append(FollowUp("Sanitise/escape logs; investigate source of injected log text", "security", Priority.P2))
if r.blocker and first_p1 and f.priority is Priority.P1:
```

The saved JSON for this follow-up is the same line as today: `{"item": "...", "owner": "security", "priority": "P2"}`.

## Risks

- **Size:** about 35 files change. Mitigation: the contract test goes first and stays green after each module; convert layer by layer from `sim` up.
- **Hidden contract break:** an enum or dataclass leaks into the JSON. Mitigation: AC-DL2 compares the files byte for byte.
- **Over-strict check:** it blocks a real need. Mitigation: a short allowlist with a reason each, and a stale entry fails so it cannot grow unseen.
- **Merge conflicts:** it touches what #107 and #108 touch. Mitigation: it lands last, and task 1 re-audits on the merged `main`.
- **Gemini output:** the model returns a value outside an enum. Mitigation: `Submitted.from_args` reports it as a problem the model reads and fixes, as today.

## Tasks

- [ ] Rebase on `main` after #107 and #108, run the checker with `--list`, update the audit table
- [ ] Tests first: `test_words`, `test_report_contract`, `test_report_types`, `test_sim_data`, `test_check_typed_shapes`, `test_src_readme`
- [ ] `words.py`, then `sim`, `safety`, `tools`, `report/parts.py`, `core`, `journey`, `llm`, `run.py` and the scripts
- [ ] `scripts/check_typed_shapes.py` in `dev.sh check lint`, CI and pre-push; the rule and map row in the constitution (900 words or less)
- [ ] Docstrings in `run.py` and the ruff-excluded files; `check_docstrings.py` defaults; rewrite stub docstrings
- [ ] Bring `src/README.md` up to date
- [ ] Bump `VERSION`, `CHANGELOG.md`, update the AC tests, `Closes #106`
