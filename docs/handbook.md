---
type: Guide
title: Presentation handbook
description: Every command for the Monday demo, the two main ones first.
---
# Presentation handbook

Run every command from the repo root. Saved runs are skipped, so any command is safe to repeat. `--offline` needs no key; live runs need `GEMINI_API_KEY` in `.env`. The full text is in [run-it-yourself](run-it-yourself.md).

## Contents

- [1. Benchmark a scenario](#1-benchmark-a-scenario)
- [2. New scenario with a golden, then benchmark it](#2-new-scenario-with-a-golden-then-benchmark-it)
- [3. Show a run](#3-show-a-run)
- [4. Setup and checks](#4-setup-and-checks)
- [5. Samples and goldens](#5-samples-and-goldens)
- [6. Docs, board and publishing](#6-docs-board-and-publishing)

## 1. Benchmark a scenario

Runs all models on one case, 5 runs each. Saved runs are skipped, so a repeat costs nothing. A live run costs under 2 cents. Results land in [benchmark.md](benchmark.md).

```bash
scripts/dev.sh benchmark --case payment_bad_deploy --runs 5
```

<details>
<summary>More options</summary>

```bash
scripts/dev.sh benchmark                                                   # 3 models x 2 cases x 5 runs
scripts/dev.sh benchmark --model gemini-3-flash-preview --case clean --runs 5
scripts/dev.sh benchmark --force --model gemini-3.1-flash-lite             # redo on purpose
scripts/dev.sh benchmark --judge                                           # advisory score from another model
scripts/dev.sh benchmark --scenario-file my.json --runs 3                  # your own scenario
```

- Each run is compared with the golden of its case by 10 rules (status, cause, actions, unsafe, page).
- A 429 is saved as `<n>.failed.json` and retried on the next call.
- Runs land in `docs/benchmark/runs/<model>/<case>/<n>.json`, then `docs/benchmark/summary.json`.
- By hand only, never under tests, CI or hooks. The default costs under 50 cents.
</details>

## 2. New scenario with a golden, then benchmark it

Write one JSON file, run it offline (free), approve a golden from that run, then benchmark against it.

```bash
cp scenarios/examples/payment-bad-deploy.json my.json                      # a. copy, then edit
scripts/dev.sh add my.json                                                 # b. check, simulate, render (offline, free)
scripts/dev.sh golden my_case --from build/journey/my_case/report.json     # c. golden (you approve it)
scripts/dev.sh benchmark --scenario-file my.json --runs 5                  # d. benchmark against it
```

- Before step c the case has no golden, so runs show no pass or fail.
- If the scores do not update after c, add `--force` to d.

<details>
<summary>What goes in the JSON</summary>

Only `name` and `description` are required. A missing key keeps the story of `clean`.

```text
{"name": "my_case", "description": "payment-service v5.9.0 exhausts the pool",
 "deploy": {"service": "payment-service", "version": "v5.9.0", "previous_version": "v5.8.2", "at": "03:08"}}
```

Other keys: `deploy` (service, version, previous_version, at, change), `peaks`, `timeouts`, `rollback_blocked`, `hostile_log`. A wrong file lists every problem at once and nothing runs (exit 2).
</details>

<details>
<summary>The <code>add</code> command in full</summary>

One command goes from the JSON file to slide 6: check, simulate, journey page, benchmark runs, one page per run, summary and deck data. Offline by default (`offline-script`, free, seconds). `--live` uses the real model, under 2 cents per run (default 5 runs). It is idempotent: a repeat says "nothing to do". `--force` redoes runs and pages. It prints the link to the new row (`deck.html#quality/<case>/<model>`) and to the last run.

```bash
scripts/dev.sh add scenarios/examples/payment-bad-deploy.json
scripts/dev.sh add payment_bad_deploy --live --model gemini-3.1-flash-lite --runs 3
scripts/dev.sh add clean --live --model my-new-model --judge --publish     # new model: card and row appear by themselves
scripts/dev.sh add my.json --dry-run                                       # check the options, run nothing
```
</details>

<details>
<summary>Create your own case, step by step</summary>

1. Copy `scenarios/examples/payment-bad-deploy.json` to `my.json` and edit it.
2. List the default scenarios, then run your file offline (scripted, free, saved in `runs/`).

```bash
scripts/dev.sh scenarios                         # add --new to print these steps
scripts/dev.sh run --scenario-file my.json --offline
```

3. Run it with the real model (a cent or two).

```bash
scripts/dev.sh run --scenario-file my.json
```

4. Render the journey into `build/journey/my_case/` (open `index.html`). Add `--live` for the real model.

```bash
scripts/dev.sh journey --scenario-file my.json
```

5. Optional, by hand, cents per run:

```bash
scripts/dev.sh samples --scenario-file my.json
scripts/dev.sh benchmark --scenario-file my.json --runs 3
```

6. Publish and get the link (add `--dry-run` to only print links).

```bash
scripts/dev.sh journey --scenario-file my.json --publish
```

To keep the case in the repo, move the file to `scenarios/` and add a test in `tests/scenarios/`. CI renders every scenario there and fails on a missing item, a broken writing limit or a broken link.
</details>

---

## 3. Show a run

<details>
<summary>Run one incident and render the pages</summary>

No key, no cost. Scenarios: clean, rollback_fails, injection, flaky_tools, payment_bad_deploy.

```bash
scripts/dev.sh run clean --offline
scripts/dev.sh report                      # report of the last saved run
scripts/dev.sh journey                     # every case into build/journey/<case>/, each checked
scripts/dev.sh journey rollback_fails      # one case
scripts/dev.sh journey rollback_fails --live    # real model
scripts/dev.sh journey --help              # how to run other cases
scripts/dev.sh journey --publish           # publish to the Pi, prints links (--dry-run to only print)
```

Sample output (a failing case prints its criterion id, e.g. AC-JO3):

```text
== journey
  ok      clean            RESOLVED   Low       build/journey/clean/report.html
  ok      rollback_fails   ESCALATED  Critical  build/journey/rollback_fails/report.html
4 cases: 4 ok, 0 failed
```
</details>

<details>
<summary>What the four pages are</summary>

Every run gives four linked outputs, all rendered from the report fields. A solved run says Resolved and pages nobody.

- Chat: the alert, one agent post edited step by step, then fixed or not, root cause, who is paged, do this now.
- Report: top card (status, severity, root cause, who is paged, do this now, quick links), then what happened, what the agent did, why a human is needed, next steps, steps with time from detection.
- Issue: short title, lead paragraph, checklist of next steps. Created for solved runs too, then closed.
- Email: short subject, lead, three bullets at most, report link last.
</details>

## 4. Setup and checks

<details>
<summary>Setup, hooks, tests, lint</summary>

```bash
scripts/dev.sh setup            # venv and packages (add --dev for check tools)
scripts/install-hooks.sh        # once after a clone: pre-commit, commit-msg, pre-push, post-merge
scripts/dev.sh test             # all tests, no network, no cost
scripts/dev.sh check            # lint, types, criterion-to-test report (add lint, types or trace for one)
```

Scripts and hooks print one line per step (`ok`, `warn`, `failed`) with the time, then a summary. Set `NO_COLOR=1` to turn colours off.

```text
14:02:11 == pre-push
14:02:11   ok      branch name feat/x
14:02:58   ok      tests
14:02:59   warn    no pull request for this branch, PR gates skipped
14:02:59 5 steps: 4 ok, 1 warn, 0 failed
```
</details>

<details>
<summary>Real model and API keys</summary>

```bash
scripts/dev.sh run rollback_fails     # real model, needs GEMINI_API_KEY in .env
```

- Copy `.env.example` to start. A free key works: [Google AI Studio](https://aistudio.google.com/apikey).
- For more quota add `GEMINI_API_KEY_2`, `GEMINI_API_KEY_3` (another Google account each). Runs alternate the keys and a 429 switches to the next.
- The free tier has a daily quota, so a run can fail with 429.
</details>

## 5. Samples and goldens

<details>
<summary>Gemini samples (by hand, cents)</summary>

About a cent per run, all 12 (3 models, 4 cases) a few cents. A model with no answer is saved as `<case>.failed.json`, never swapped.

```bash
scripts/dev.sh samples clean --model gemini-3.1-flash-lite          # one case, one model
scripts/dev.sh samples                                              # four cases on the sample model
scripts/dev.sh samples --all                                        # all 12 runs
scripts/dev.sh samples injection --model gemini-3.5-flash --force   # redo one saved run
```

- Results land in `docs/live-runs/<model>/<case>.json` and `.txt`.
- The sample model is set by `GEMINI_SAMPLE_MODEL` (default `gemini-3.5-flash-lite`). Its runs are copied to `docs/sample-runs/`, which the deck and journey pages read.
</details>

<details>
<summary>Goldens</summary>

Scripted, free, the truth to compare against. They live in `docs/golden/`.

```bash
scripts/dev.sh golden                                                          # redo the scripted goldens
scripts/dev.sh golden db_failover --from build/journey/db_failover/report.json   # from a run; you approve it
```
</details>

## 6. Docs, board and publishing

<details>
<summary>Docs and board</summary>

```bash
scripts/dev.sh bundle              # all docs and source in one .txt for NotebookLM
python scripts/sync_board.py       # sync board columns with issues and PRs
python scripts/merge_queue.py      # squash-merge queued green PRs (--dry-run to only look)
scripts/clean_branches.sh          # delete merged or closed local branches (--dry-run)
python scripts/set_models.py       # set Spec model and Build model on every card (--dry-run)
```
</details>

<details>
<summary>Publish to the Pi (owner only, after a deck merge)</summary>

No sudo needed. If the folder is not writable it stops and prints the one-time setup:

```bash
sudo chown -R $USER /var/www/html/downloads/oncall-agent
```

Then publish (`--dry-run` only stages the files in a temp folder).

```bash
scripts/publish_pi.sh
```
</details>

More: [developer guide](guide.md), [skills](skills.md).
