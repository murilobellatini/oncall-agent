---
type: Spec
title: SPEC v0.81.0 Verbose run report
release: v0.81.0
version: 0.81.0
issue: 175
prd: PRD-v0.81.0.md
status: draft
---
# SPEC v0.81.0: Verbose run report

**Issue:** [#175](https://github.com/murilobellatini/oncall-agent/issues/175) | **Version:** 0.81.0 | **PRD:** [PRD-v0.81.0](PRD-v0.81.0.md)

Recommended model for the build: Sonnet (as set on the issue).

## Design

- **Flag:** `--verbose` in `run.py`, `store_true`, default off. No other script gets it. `Agent` takes an optional `recorder`, `None` by default, so benchmark, add, journey and samples run the old path.
- **Where data is captured:**
  - input: `run.py` writes it once before the first step: scenario name, params (`--max-steps`, `--model`, `--offline`, `--require-approval`, scenario file path), the system instructions (`SYSTEM`), the first brief (`brief(world)`) and the tool names.
  - tool calls: `Agent._call` hands the recorder the step, tool name, args, return and seconds.
  - Gemini: `Agent.run` hands the recorder the `system`, `history`, `decls` and `only` it passes to `llm.generate`, plus the usage of the answer. This is what the client builds its body from. The key and URL are not in it: the client adds them later, in `_post_one_key`.
- **Files** in `runs/<scenario>-<time>/`: `report.json` and `report.html` as today, plus `verbose.json` only when on. One file with the keys `verbose_version` (1), `input`, `tool_calls`, `requests`, in step order.
- **Secrets:** the recorder never sees `api_key`. A second guard scrubs every string before writing: each loaded key value (`env_keys()`) and any `AIza...` token become `[redacted]`.
- **Size limits:** a request repeats the history, so step 1 stores it in full and later steps store only the messages added since the last request. A string over 20,000 characters is cut with `... [cut, N more characters]`. The file is written once at the end.
- **Page:** `render_page` gets an optional `verbose` argument, `None` by default. Only when given, `report.html` adds a section "Every field of the report": one closed `<details>` per key of `report.to_dict()`, value as pretty JSON, and a links row to `report.json` and `verbose.json`. With `None` the page is exactly today's. `run.py` loads the log it just built and passes it. Journey and benchmark pages never pass it.
- **Contract:** `IncidentReport` and `schema_version` 3 do not change; no change to propose. `verbose.json` is its own file and `IncidentReport.from_dict` never reads it.

## Mock

Page section, all closed:

```
Every field of the report                  [report.json] [verbose.json]
> incident_id    INC-20261202-0316
> status         RESOLVED
> summary        fraud-detection-service v2.3.1 leaked ...
> root_cause     culprit_service, category, confidence ...
> evidence       8 items
> timeline       6 items
> actions        2 items
> steps          14 items
> meta           model, steps, tokens, schema_version ...
> ... every other key, one line each, click to open
```

`verbose.json`:

```json
{
  "verbose_version": 1,
  "input": {
    "scenario": "clean",
    "params": {"max_steps": 12, "offline": true, "model": null},
    "system": "You are an on-call incident agent ...",
    "first_data": "Alert: fraud-detection-service error rate 18% ...",
    "tools": ["get_recent_deployments", "get_error_logs"]
  },
  "tool_calls": [
    {"step": 1, "name": "get_recent_deployments", "args": {}, "return": {"deploys": []}, "seconds": 0.0}
  ],
  "requests": [
    {"step": 1, "system": "...", "history": [], "tools": [], "only": null, "usage": {"prompt": 812, "output": 40}}
  ]
}
```

## Test strategy

Fakes only: `ScriptedLLM` offline, a fake HTTP client for the Gemini body, temp folders. No network, no cost, never a live model. The no-regression tests compare against committed files and run in the pre-push hook like all tests.

## Acceptance criteria

### VB1 The switch
- **AC-VB1.1** Given `run.py --verbose --offline`, when it finishes, then the run folder holds `report.json`, `report.html` and `verbose.json`. *Test: `unit/test_verbose_run`*
- **AC-VB1.2** Given `run.py` without `--verbose`, then no `verbose.json` is written, and `--help` lists the flag as off by default. *Test: `unit/test_verbose_run`*
- **AC-VB1.3** Given the benchmark, add, journey and samples code, then none accepts or reads a verbose flag, and they call `Agent` with `recorder=None`. *Test: `unit/test_verbose_run`*

### VB2 What is saved
- **AC-VB2.1** Given a verbose scripted run of `clean`, then `input` holds the scenario, params, system instructions, first data and tool names. *Test: `unit/test_verbose_log`*
- **AC-VB2.2** Given the same run, then `tool_calls` has one entry per tool call, in order, with args and return, matching the report `steps`. *Test: `unit/test_verbose_log`*
- **AC-VB2.3** Given a fake Gemini HTTP client, when a verbose run goes through it, then `requests` holds the system, history and tools sent and the usage returned, for every step. *Test: `unit/test_verbose_log`*
- **AC-VB2.4** Given a key set in the env and in the fake request URL and headers, then none of `verbose.json`, `report.json`, `report.html` contains the key value or an `AIza` token. *Test: `unit/test_verbose_secrets`*
- **AC-VB2.5** Given a string over 20,000 characters, then it is cut with the marker, and later requests hold only the new messages. *Test: `unit/test_verbose_log`*

### VB3 The page
- **AC-VB3.1** Given a verbose report, then `report.html` has one closed `<details>` per key of `report.to_dict()`, so no field is missing. *Test: `unit/test_verbose_page`*
- **AC-VB3.2** Given the same page, then it links to `report.json` and `verbose.json`, and both files exist next to it. *Test: `unit/test_verbose_page`*
- **AC-VB3.3** Given the schema 2 report `tests/fixtures/report_schema2.json`, then the page renders and lists the keys it has. *Test: `unit/test_verbose_page`*

## No regression

Nothing outside `--verbose` may change. Each point has its test.

**(a) Flag off is identical.**
- **AC-NR1.1** Given the four default scenarios offline and the file `scenarios/examples/payment-bad-deploy.json`, when `run.py` runs without `--verbose`, then `report.json` equals the committed golden byte for byte (`docs/golden/<case>.json`; for the file, a new `tests/fixtures/golden_payment-bad-deploy.json`), and the printed output equals `docs/golden/<case>.txt` with clock stamps and tool seconds masked. *Test: `unit/test_verbose_noreg`*
- **AC-NR1.2** Given the same five runs, then the folder holds exactly `report.json` and `report.html`, and `report.html` equals what `render_page(report)` gives. *Test: `unit/test_verbose_noreg`*
- **AC-NR1.3** Given the same five runs with `--verbose`, then `report.json` is still the golden byte for byte: the switch adds files, never changes the report. *Test: `unit/test_verbose_noreg`*

**(b) Other tools tolerate the new file.**
- **AC-NR2.1** Given a run folder that also holds `verbose.json`, then the benchmark (`saved_runs`, `run_all`), samples, `render_runs`, journey build, `scripts/dev.sh add` and the deck data build give the same result as without it. *Test: `unit/test_verbose_noreg`*
- **AC-NR2.2** Given the evaluation compare on a report with and without a `verbose.json` next to it, then the output is equal. *Test: `unit/test_verbose_noreg`*
- **AC-NR2.3** Given the contract, then `schema_version` is 3, the keys of `IncidentReport.to_dict()` are those of [report-schema.md](https://github.com/murilobellatini/oncall-agent/blob/main/docs/reference/report-schema.md), and `from_dict` ignores `verbose.json`. *Test: `unit/test_report_contract` and `unit/test_verbose_noreg`*

**(c) The nightly keeps working.**
- **AC-NR3.1** Given `.github/workflows/nightly-run.yml`, then the scripted step is still before the real step, neither passes `--verbose`, there are two `check_run.py` calls and the failure step calls `nightly_issue.py`. *Test: `unit/test_nightly_run` (existing, kept green) and `unit/test_verbose_noreg`*
- **AC-NR3.2** Given the offline run the workflow uses (`dev.sh run clean --offline`) in a temp folder, then `check_run.py clean` finds `runs/clean-*/report.json` and passes, and `nightly_issue.py` with a fake `gh` behaves as before. *Test: `unit/test_verbose_noreg` and `unit/test_nightly_run`*

## Confirm after the merge

Re-run these once the build is merged to see nothing broke.

- [ ] Offline, free: `scripts/dev.sh journey --runs`, then `scripts/dev.sh add` on an existing case. Pages and runs come out the same and `git status` is clean.
- [ ] Live, cents: run the nightly by hand with `gh workflow run nightly-run.yml` and read the result: [nightly runs](https://github.com/murilobellatini/oncall-agent/actions/workflows/nightly-run.yml) (owner)

## Tasks

- [ ] Tests first, with the new golden for the scenario file
- [ ] Recorder in `core/`, scrub, `--verbose` in `run.py`, collapsed fields in `journey/page.py`
- [ ] One line on `--verbose` in `docs/run-it-yourself.md`
- [ ] Bump `VERSION`, `CHANGELOG.md`
