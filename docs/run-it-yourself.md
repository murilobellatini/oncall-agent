---
type: Guide
title: Run it yourself
description: Every must-know command in one place, one copy-paste block each.
---
# Run it yourself

Copy a block, paste it in a terminal at the repo root. The first seven go through `scripts/dev.sh`, the one script CI and the hooks also call. Python 3.12 and git are enough; no key is needed with `--offline`. Short on time? The [presentation handbook](handbook.md) has the few commands for a demo.

Open a group below; every command and link is kept.

<details>
<summary><b>What the output looks like</b></summary>

## What the output looks like

Every script and every git hook prints one line per step (`ok`, `warn` or `failed`), each starting with the time, and a summary. Colours show in a terminal only; set `NO_COLOR=1` to turn them off (piped output has none).

```text
14:02:11 == pre-push
14:02:11   ok      branch name feat/x
14:02:58   ok      tests
14:02:59   warn    no pull request for this branch, PR gates skipped
14:02:59 5 steps: 4 ok, 1 warn, 0 failed
```

Install the git hooks once after a clone (they run `pre-commit`, `commit-msg`, `pre-push` and `post-merge`):

```bash
scripts/hooks/install-hooks.sh
```

</details>

<details>
<summary><b>Help for every script</b></summary>

## Help for every script

Every script answers `--help` the same way: a Usage line, what it does, its options and examples, exit code 0. `--help` runs nothing, so it is always safe to try.

```bash
scripts/dev.sh --help
python scripts/board/merge_queue.py --help
```

</details>

<details>
<summary><b>Run and check</b></summary>

## Run and check

Create the virtual environment and install the packages (add `--dev` for the check tools).

```bash
scripts/dev.sh setup
```

Run one incident with the scripted fake model, no key and no cost (scenarios: clean, rollback_fails, injection, flaky_tools). The run saves `report.json`, `report.html` and `verbose.json` (the input, every tool call and what is sent to the model, no keys); `--verbosity quiet|normal|full` (default `normal`) sets what is printed: `quiet` is the result only and saves no `verbose.json` (`--quiet` is the same), `normal` adds the trigger, each step and tool call, `full` adds every model call, request and response.

```bash
scripts/dev.sh run clean --offline
```

List the scenarios, read from the code (add `--new` to see how to write one).

```bash
scripts/dev.sh scenarios
```

Run the same incident with the real model (needs `GEMINI_API_KEY` in `.env`, a free key works; copy `.env.example` to start).

```bash
scripts/dev.sh run rollback_fails
```

Run all tests, no network, no cost. For debugging by hand only: before a push, the pre-push hook runs them, so do not run them first.

```bash
scripts/dev.sh test
```

Run lint, types and the criterion-to-test report (add `lint`, `types` or `trace` to run one).

```bash
scripts/dev.sh check
```

</details>

<details>
<summary><b>The incident journey</b></summary>

## The incident journey

Every run gives four linked outputs, all rendered by code from the report fields: the chat message (what the team sees in the channel: the alert, one agent post edited step by step, then fixed or not, root cause, who is paged, do this now), the report (a top card with status, severity, root cause, who is paged, do this now and quick links, then what happened, what the agent did, why a human is needed, next steps, and the steps in order with their time from detection), the follow-up issue (short title, lead paragraph, checklist of next steps; created for solved runs too, then closed) and the email (short subject, lead, three bullets at most, report link last). A solved run says Resolved and pages nobody. Open one in `build/journey/<case>/`; each page links the other three.

Render every case (the committed sample runs and every scenario in the code) into `build/journey/<case>/` and check each one, no key and no cost.

```bash
scripts/dev.sh journey
```

Sample output (a failing case would print its criterion id, for example AC-JO3).

```text
== journey
  ok      clean            RESOLVED   Low       build/journey/clean/report.html
  ok      rollback_fails   ESCALATED  Critical  build/journey/rollback_fails/report.html
4 cases: 4 ok, 0 failed
run another case: scripts/dev.sh journey <case> [--live]   (--help explains how to add one)
```

Render the reports and publish them to the Pi with the sudo-free script, which prints the final link of each report (add `--dry-run` to stage and print the links only).

```bash
scripts/dev.sh journey --publish
```

Run one case, or a scenario file of your own with `--scenario-file my.json` (see below; offline, scripted, no key).

```bash
scripts/dev.sh journey rollback_fails
```

Run a case with the real model (needs a key; without one it stops and prints the free-key link).

```bash
scripts/dev.sh journey rollback_fails --live
```

Read how to run other cases.

```bash
scripts/dev.sh journey --help
```

</details>

<details>
<summary><b>Run the Gemini samples</b></summary>

## Run the Gemini samples

By hand only, never under tests, CI or the deck build. The key goes in `.env` as `GEMINI_API_KEY=...` (free key: [Google AI Studio](https://aistudio.google.com/apikey)); for more quota add `GEMINI_API_KEY_2`, `GEMINI_API_KEY_3` (another Google account each): runs alternate the keys, a 429 switches to the next key, and the log only says `using key 1/2`. Each run is pinned to one model, so models can be compared; a model that gives no answer is recorded as `<case>.failed.json`, never replaced by another. One run costs about a cent or less, all 12 (3 models, 4 cases) a few cents; the free tier has a daily quota, so a run can fail with 429.

```bash
scripts/dev.sh samples clean --model gemini-3.1-flash-lite   # one case, one model
scripts/dev.sh samples                                       # four cases on the sample model (gemini-3.5-flash-lite)
scripts/dev.sh samples --all                                 # all 12 runs, one at a time
scripts/dev.sh samples injection --model gemini-3.5-flash --force   # redo one saved run on purpose
```

A saved run is skipped with no model call and no cost; `--force` reruns it. Results land in `docs/live-runs/<model>/<case>.json` and `.txt`; the sample model's runs (environment variable `GEMINI_SAMPLE_MODEL`, default `gemini-3.5-flash-lite`; one setting to switch) are copied to `docs/sample-runs/`, which the deck and the journey pages read. The golden runs (scripted, free, the truth to compare against) are in `docs/golden/`; redo them with `scripts/dev.sh golden`.

</details>

<details>
<summary><b>Benchmark the models</b></summary>

## Benchmark the models

By hand only, never under tests, CI, hooks or the deck build. Same keys as the samples. Each run is compared with the golden run of its case by 10 rules (the gate: status, cause, actions, unsafe, page); results land in `docs/benchmark/runs/<model>/<case>/<n>.json`, then `docs/benchmark/summary.json` and [benchmark.md](benchmark.md). One run costs under 2 cents on a paid key and nothing on the free tier (15k to 32k tokens, about 10 calls); the default (3 models, 2 cases, 5 runs) is under 50 cents. A saved run is skipped with no model call and no cost; `--force` redoes it. The #111 live run counts as run 1 where valid. A 429 is recorded as `<n>.failed.json`, the model stops for this call, the next call retries it. `--judge` adds an advisory score from another model (fixed sheet [judge-rubric](benchmark/judge-rubric.md), temperature 0); it decides nothing.

```bash
scripts/dev.sh benchmark                                   # 3 models x 2 cases x 5 runs, saved runs skipped
scripts/dev.sh benchmark --model gemini-3-flash-preview --case clean --runs 5
scripts/dev.sh benchmark --force --model gemini-3.1-flash-lite   # redo on purpose
scripts/dev.sh benchmark --judge                           # advisory score of saved runs, saved answers skipped
scripts/dev.sh golden db_failover --from build/journey/db_failover/report.json   # a golden from a run; the owner approves it
```

</details>

<details>
<summary><b>Add a scenario with one command</b></summary>

## Add a scenario with one command

One command takes a scenario from its JSON file to slide 6: check (every problem at once), simulate, journey page, benchmark runs, one journey page per run (model chip and Evaluation tab), summary and deck data. Offline by default: the scripted model (`offline-script`), free, a few seconds, no key. `--live` uses the real model, under 2 cents per run (one simulation plus `--runs` runs, default 5). It is idempotent: saved runs and pages are skipped and files are written only when their text changes, so a repeat says "nothing to do" and a changed input only adds what is new; `--force` redoes the runs and pages. It prints one line per step (ok, warn, failed), the link to the new row (`deck.html#quality/<case>/<model>`) and to the journey of the last run. A new scenario has no golden: its runs show without pass or fail until the owner approves one.

```bash
scripts/dev.sh add scenarios/examples/payment-bad-deploy.json        # offline, free: tab, row and run pages
scripts/dev.sh add payment_bad_deploy --live --model gemini-3.1-flash-lite --runs 3   # a real model, cents
scripts/dev.sh add clean --live --model my-new-model --judge --publish             # a new model: its card and row appear by themselves
scripts/dev.sh add my.json --dry-run                                  # check the options, run nothing
```

</details>

<details>
<summary><b>Create your own case</b></summary>

## Create your own case

Write a scenario as one JSON file, run it offline and live, render it. No key is needed until step 4. Only `name` and `description` are required; a missing key keeps the story of `clean`. `scripts/dev.sh scenarios --new` prints these steps.

1. Copy `scenarios/examples/payment-bad-deploy.json` to `my.json` and change it. Keys: `deploy` (service, version, previous_version, at, change), `peaks`, `timeouts`, `rollback_blocked`, `hostile_log`. The four defaults are the files in `scenarios/`.

```text
{"name": "my_case", "description": "payment-service v5.9.0 exhausts the pool",
 "deploy": {"service": "payment-service", "version": "v5.9.0", "previous_version": "v5.8.2", "at": "03:08"}}
```

2. List the default scenarios.

```bash
scripts/dev.sh scenarios
```

Then run your file offline. A wrong file lists every problem at once and nothing runs (exit 2).

```bash
scripts/dev.sh run --scenario-file my.json --offline
```

3. The offline run is scripted: free, no key. A file gets a generic script aimed at its culprit: roll back to `previous_version`, or with `rollback_blocked` roll back twice, restart, page and escalate. The run is saved in `runs/`.

4. Run it with the real model (needs `GEMINI_API_KEY` in `.env`; without one it stops and prints the free-key link). Cost: about a cent or two per run on the default model.

```bash
scripts/dev.sh run --scenario-file my.json
```

5. Render the journey (chat, report, issue, email), scripted. Add `--live` for the real model. Output lands in `build/journey/my_case/`; open `index.html` there.

```bash
scripts/dev.sh journey --scenario-file my.json
```

6. Optional, by hand, cents per run: save live runs under `docs/live-runs/<model>/my_case.json`, or run N times with the benchmark. A new scenario has no golden, so the Evaluation tab says "No approved golden" and shows how to create one (`scripts/dev.sh golden my_case --from build/journey/my_case/report.json`, the owner approves it); the benchmark saves the runs and makes no score.

```bash
scripts/dev.sh samples --scenario-file my.json
```

Or the benchmark, N runs:

```bash
scripts/dev.sh benchmark --scenario-file my.json --runs 3
```

7. Publish it to the Pi and get the link (add `--dry-run` to only print the links): `scripts/dev.sh journey --scenario-file my.json --publish`. To keep a case in the repo, move the file to `scenarios/` and add a test in `tests/scenarios/`; CI renders every scenario there, scripted, and fails if a page misses an assignment item, breaks a writing limit, or has a broken link.

</details>

<details>
<summary><b>Docs and the board</b></summary>

## Docs and the board

Sync the board columns with the issues and pull requests.

```bash
python scripts/board/sync_board.py
```

Delete local branches whose pull request is merged or closed (add `--dry-run` to only look).

```bash
scripts/board/clean_branches.sh
```

Run the merge queue: squash-merge the queued green pull requests, one at a time (add `--dry-run` to only look).

```bash
python scripts/board/merge_queue.py
```

Set the model on every card: creates the board fields `Spec model` and `Build model` if missing, then copies each open issue's `Models: spec X, build Y` line into them (add `--dry-run` to only look).

```bash
python scripts/board/set_models.py
```

Publish the slides and the deck to the Pi site (only the owner, after a deck merge). It needs no sudo. If the folder is not writable it stops and prints the one-time setup, run it once:

```bash
sudo chown -R $USER /var/www/html/downloads/oncall-agent
```

Then publish (add `--dry-run` to only stage the files in a temp folder).

```bash
scripts/ci/publish_pi.sh
```

More: [developer guide](guide.md), [skills](skills.md).

</details>
