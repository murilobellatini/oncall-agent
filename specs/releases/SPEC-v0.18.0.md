---
type: Spec
title: SPEC v0.18.0 Typed steps in logs and reports
release: v0.18.0
version: 0.18.0
issue: 55
prd: PRD-v0.18.0.md
status: built
---
# SPEC v0.18.0: Typed steps in logs and reports

**Issue:** [#55](https://github.com/murilobellatini/oncall-agent/issues/55) | **Version:** 0.18.0 | **PRD:** [PRD-v0.18.0](PRD-v0.18.0.md)

## Test strategy

- No real LLM, no network, no cost. Tests use the scripted offline mode (`ScriptedLLM`, scripts `clean`, `rollback_fails`, `injection`, `flaky_tools`) and small fixtures of old reports.
- New `tests/unit/test_steps.py` for the model and the log line. New cases in `tests/unit/test_report.py`, `tests/unit/test_answer_deck.py`, `tests/scenarios/test_loop.py`.
- Failure paths first: a step without a type fails the check on purpose.
- What the offline run proves: every step has a valid type and category, the order, the guard and failsafe steps, the log format, the JSON, the deck data and the legend. What it cannot prove: how a real model words its reasoning, or how many steps it takes. Only a real run shows that.
- A real Gemini run is never part of the tests. Regenerating the samples is manual and needs approval (AC-TS5.1).

## Acceptance criteria

### T1 Step model
- **AC-TS1.1** Given any run, when it ends, then every step has a `type` in reasoning, action, observation, guard_decision and a `category` in read, guarded_action, failsafe. *Test: `unit/test_steps`*
- **AC-TS1.2** Given a call to a read tool, when the loop runs it, then its steps are category read; given a mutating tool or `page_oncall` by the model, then guarded_action. *Test: `unit/test_steps`*
- **AC-TS1.3** Given the harness pages on its own (forced page), then the step is an action of category failsafe. *Test: `scenarios/test_rollback_fails`*
- **AC-TS1.4** Given a denied call, when the guard refuses, then a guard_decision step holds the reason and no action or observation follows for that call. *Test: `scenarios/test_injection`*
- **AC-TS1.5** Given the model sets a type or category in its reply, when the loop runs, then it is ignored: only the harness sets them. *Test: `unit/test_steps`*

### T2 Report JSON
- **AC-TS2.1** Given a run, when the report is built, then `steps` lists every step in order with `n`, `type`, `category`, `text`, `tool` (or null). *Test: `unit/test_report`*
- **AC-TS2.2** Given an old sample report with no `steps`, when loaded, then it still loads and every old field is unchanged. *Test: `unit/test_report`*
- **AC-TS2.3** Given the new report, when compared with the old schema, then no old field is removed or renamed. *Test: `unit/test_report`*

### T3 Run log
- **AC-TS3.1** Given a run, when the log prints, then each line starts with `[step NN]`, the type in plain words and the category, then the text. *Test: `unit/test_steps`*
- **AC-TS3.2** Given the same run, when the log and the report are compared, then they list the same steps in the same order. *Test: `scenarios/test_loop`*

### T4 Deck
- **AC-TS4.1** Given the data file, when `make_deck.py` builds it, then each log step carries `type` and `category` copied from the report, none inferred. *Test: `unit/test_answer_deck`*
- **AC-TS4.2** Given `docs/site/deck.js`, when read, then `kind()` has no tool-name list and colours come only from `type` and `category`. *Test: `unit/test_answer_deck`*
- **AC-TS4.3** Given the run view, when opened, then a legend names the 4 types and 3 categories with the colour each uses. *Test: `unit/test_answer_deck`*

### T5 Sample runs
- **AC-TS5.1** Given the 4 files in `docs/sample-runs/`, when the release ships, then each report has `steps` and each log has the new format. *Test: `unit/test_answer_deck`*
- **AC-TS5.2** Given the owner has not approved a real run, when samples are updated, then they are marked derived, not recorded. *Test: manual (checked at close)*

## Tasks

- [x] Tests first: `test_steps`, new cases in `test_report` and `test_answer_deck`, a log-format test in `test_loop`
- [x] `report/steps.py`: the step record, the type and category names, one place
- [x] `core/agent.py`: emit each step once, to the log and to the list
- [x] `report/schema.py`: `steps` field and `meta.schema_version` (render text unchanged)
- [x] `scripts/make_deck.py`, `docs/site/deck.js`, `docs/site/deck.css`: read the fields, add the legend
- [x] Sample runs: free backfill with `scripts/backfill_steps.py`, marked derived (open question 1, option B)
- [x] Bump `VERSION` to 0.18.0, `CHANGELOG.md`, ACs name their tests

## Design

### (a) The step model

Types and categories live in one file, `report/steps.py` (new). Dependencies point down: `core` imports it.

| Type | Plain word in the log | What it is |
|---|---|---|
| reasoning | reasoning | the model's words: its text and the `rationale` of a call |
| action | action | a tool call the model asked for, or the harness made |
| observation | observation | what came back: result, error, retry, post-action verification |
| guard_decision | guard decision | the guard allowed or denied a call |

| Category | Meaning |
|---|---|
| read | a read-only investigation tool |
| guarded_action | changes the world (rollback, restart, scale out, page by the model), so it passes the guard |
| failsafe | the harness acts by itself: forced page, step budget, status override |

Reasoning and observation take the category of the call they belong to.

Where the loop produces each step (`core/agent.py`, today's lines in brackets):

| Where | Step | Today |
|---|---|---|
| `run()`, text part of a reply | reasoning | `THOUGHT` |
| `_execute()`, `rationale` | reasoning | `REASONING` |
| `_execute()`, the proposed call | action | `DECISION` |
| `_handle_call()`, `submit_report` | action (read) | `DECISION` |
| after `guard.check()`, denied | guard_decision | `GUARDRAIL DENIED` |
| after `guard.check()`, allowed a guarded action | guard_decision (allowed) | silent |
| `_execute()`, result or error, retry | observation | `RESULT`, `RETRY` |
| `_verify()` | observation (guarded_action) | `VERIFY` |
| `_force_page()` | action, category failsafe, then its guard_decision | `[final] GUARDRAIL` |

A `submit_report` that fails validation is an observation with the errors. The last-chance tool restriction (`only` in `llm.generate`) adds a failsafe guard_decision step: "step budget: only submit_report or page_oncall".

### (b) Report JSON change

New top-level field, added next to `timeline`:

```json
"steps": [
  {"n": 5, "type": "action", "category": "guarded_action", "tool": "rollback_deployment",
   "text": "rollback_deployment({\"version\": \"v2.3.0\", \"service\": \"fraud-detection-service\"})"}
]
```

- `IncidentReport` gets `steps: list[dict]` with a default, set by the harness like `timeline` and `meta` (the harness writes the facts).
- Nothing else changes: `timeline`, `actions`, `meta` and the model-written fields keep their names. `SUBMIT_REPORT_SPEC` (what the model fills) does not change, so the model never writes steps.
- **Backward compatibility:** the 4 sample reports have no `steps`. A reader treats a missing `steps` as an old report. `check_run.py` and the nightly job read only `status`, `meta`, so they keep working.
- **Contract:** the report is a contract, and a breaking change is proposed first. This change is additive and optional, so it is not breaking; this PRD and SPEC are still the proposal, and the owner approves by merging them. No schema version number exists today; open question 3 asks whether to add one.

### (c) The log line, as a mock

Today, the real `rollback_fails` run, steps 5 to 8:

```
[step 05] REASONING: Roll back fraud-detection-service from bad version v2.3.1 to previous version v2.3.0.
[step 05] DECISION: rollback_deployment({"version": "v2.3.0", "service": "fraud-detection-service"})
[step 05] RETRY: rollout controller timeout after 30s: deploy lock held by pipeline run #8841; retrying once
[step 05] RESULT: ERROR rollout controller timeout after 30s: deploy lock held by pipeline run #8841
[step 08] REASONING: Restart fraud-detection-service to release leaked database sessions...
[step 08] DECISION: restart_service({"service": "fraud-detection-service"})
[step 08] RESULT: {"success": true}
[step 08] VERIFY: healthy=False {"payment-service.p99_latency_ms": {"value": 1632.0, ...
[final] GUARDRAIL: harness-forced: alert metrics not verifiably back within SLO -> paged platform-oncall
```

After (mock, same run):

```
[step 05] reasoning, guarded action: Roll back fraud-detection-service from bad version v2.3.1 to previous version v2.3.0.
[step 05] guard decision, guarded action: allowed rollback_deployment (deployed 5 min ago, v2.3.0 is the previous version)
[step 05] action, guarded action: rollback_deployment({"version": "v2.3.0", "service": "fraud-detection-service"})
[step 05] observation, guarded action: retry, rollout controller timeout after 30s: deploy lock held by pipeline run #8841
[step 05] observation, guarded action: ERROR rollout controller timeout after 30s: deploy lock held by pipeline run #8841
[step 08] reasoning, guarded action: Restart fraud-detection-service to release leaked database sessions...
[step 08] guard decision, guarded action: allowed restart_service (rollback was tried first)
[step 08] action, guarded action: restart_service({"service": "fraud-detection-service"})
[step 08] observation, guarded action: {"success": true}
[step 08] observation, guarded action: verify healthy=False {"payment-service.p99_latency_ms": ...
[final]   action, failsafe: harness-forced page, alert metrics not verifiably back within SLO -> paged platform-oncall
```

- Format: `[step NN] <type>, <category>: <text>`. `[final]` replaces `[step NN]` for the harness-forced page.
- A read step looks like `[step 03] action, read: get_error_logs({...})`.
- The log is written from the same step objects as the report, so they cannot disagree.
- The guard "allowed" text needs a reason from `Guard`. That is a small change in `safety/guardrails.py` (return the reason); open question 2.

### (d) The deck reads, not infers

- `scripts/make_deck.py`: `parse_log()` and its regexes go. `load_run()` takes `rep["steps"]` and keeps `n`, `type`, `category`, `tool`, `text`. The numbers (`tools_called`, `retries`, denials) are counted from `steps`, not from text.
- `docs/site/deck.js`: `kind()` and the `ACTIONS` list go. The class of a step is `type` plus `category`, for example `act-guarded`, `obs-read`. Failure stays shown as the text "failed", not by a guessed colour.
- Colours: one CSS variable per type, and the category as a left border (read thin grey, guarded action solid, failsafe dashed red). The legend lists the 4 types and 3 categories once, above the log, built from the same names file as the data.
- `docs/site/deck-data.js` is regenerated; `test_answer_deck` already checks it is fresh.

### (e) Sample runs: cost and approval

| Run | Model calls (steps) | Tokens (prompt + output) |
|---|---|---|
| clean | 8 | 18,842 |
| rollback_fails | 11 | 26,888 |
| injection | 8 | 19,964 |
| flaky_tools | 7 | 16,374 |
| **Total** | **34** | **82,068** |

Numbers come from `meta` in `docs/sample-runs/*.json`. The model is `gemini-3.5-flash-lite` on the free tier, so the money cost is expected to be zero, but it is a real API call and it needs the owner's approval. A real run also changes the wording of the samples and the deck. The offline scripted run costs nothing and proves the format, the types and the deck wiring, but its text is scripted, not the model's.

### (f) Tests with no real LLM

- `ScriptedLLM` replays the 4 scripts through the real `Agent`, so the type, category and order of every step come from the real loop.
- `rollback_fails` script: covers forced page (failsafe). `injection` script: covers a denied restart (guard decision). `clean` covers verify.
- Fixtures: the committed old reports serve as the "no `steps`" case.
- `tests/conftest.py` already blocks sockets and the API key, so a test cannot reach a paid API.

## Open questions for the owner

Built with the recommended option for all five (B, A, A, A, A). Say so if you want another.

1. **How do the sample runs get the fields?** A: one real run of each, 34 calls, about 82k tokens, free tier, wording changes. B: derive the types from the old logs with a one-time script, no cost, marked derived (AC-TS5.2). Recommend B now, A before the interview.
2. **Log the guard decision when the call is allowed?** A: yes, for guarded actions only, with the reason. B: only on denial (log as today). Recommend A, it is the safety story the deck tells.
3. **Add a `schema_version` to the report?** A: yes, `meta.schema_version: 2`, old reports count as 1. B: no, a missing `steps` is enough. Recommend A, it is one line and makes the next change easy.
4. **Name of the second category value.** A: `guarded_action` as the issue says. B: `change`. Recommend A, no new words.
5. **Keep the old text log parser in `make_deck.py` for old runs?** A: no, the deck reads JSON only. B: keep it as a fallback. Recommend A, one way to read.
