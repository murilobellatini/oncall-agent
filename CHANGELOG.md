---
type: Changelog
title: Changelog
description: Every release with its changes.
---
# Changelog

## 0.82.2 - 2026-12-07

The containers diagram no longer shows a person being paged: a page only writes a record to the sim world, and the report goes to the Pi. The slide 5 clean case example is now two links out (report and scenario), and the publish dry run no longer fails on a pipe.

## 0.82.1 - 2026-12-07

Deck review fixes: plain words, a header link, a clean-first demo and a three-step slide 7.

**What changed**
- Safety tile removed; slide 2 opens on the clean case; the empty model row reads "no data (quota)".
- GitHub chip moved to the header; slide 7 is three step cards; jargon swapped on slides 3 to 5 and the trade-offs diagram.

## 0.82.0 - 2026-12-07

`run.py` has one flag for how much it prints: `--verbosity quiet|normal|full`, default `normal`.

**What changed**
- `normal` (default) prints the trigger (alerts and deploy), a line announcing the reasoning loop, the reasoning and decision of every step, each tool call and result, and the final IncidentReport.
- `quiet` is the old `--quiet` output byte for byte, with no `verbose.json`; `--quiet` stays as an alias.
- `full` adds every model call, request and response, printed live.
- Only `run.py` has the flag. New test `tests/unit/test_verbosity.py`.

## 0.81.1 - 2026-12-06

New page [docs/sequences.md](docs/sequences.md) with seven sequence diagrams of the code, each checked against the source.

**What changed**
- Diagrams: agent loop, how `run.py` starts, the guard, how a run ends, the verbose recorder, the journey build, benchmark and `dev.sh add`.
- Linked from `docs/README.md` and `docs/architecture.md`. Docs only: no change in `src/`, `run.py` or `scripts/`.
- New test `tests/unit/test_sequence_docs.py`.

## 0.81.0 - 2026-12-06

`run.py` now saves a verbose log by default, and its report page shows every field of the report, collapsed, with links to the raw files. `--quiet` gives the old output exactly.

**What changed**
- New `verbose.json` next to `report.json`: the input, every tool call with its return, and what is sent to the model at each step. Keys are scrubbed.
- `report.html` of a `run.py` run has a section "Every field of the report", one closed block per field, and links to `report.json` and `verbose.json`.
- Only `run.py` records (`core/recorder.py`); the benchmark, samples, journey, add and tests stay lean. The report contract and `schema_version` 3 are unchanged, and the nightly workflow is unchanged.
- New tests `test_verbose_*`, with goldens of the old output in `tests/fixtures/golden_run/`.

## 0.80.0 - 2026-12-06

Run report links in the deck open after a publish, the Table of contents and GitHub links sit in the deck footer, and the release check accepts versions a squash merge skipped, so main CI turns green.

**What changed**
- `release.yml` accepts a tag whose commit has an equal or higher `VERSION` (#168).
- `scripts/ci/publish_pi.sh` renders the journey and run pages into the stage, so a publish from any folder keeps them (before, only a folder with a fresh `build/journey` did, and the rest wiped them).
- Table of contents button and GitHub link moved from five slides to the footer; slide budgets unchanged.
- Root `setup.sh` removed; docs say `scripts/dev.sh setup`.
- New `tests/unit/test_deck_links.py`: every `page` URL of the deck data is a file the journey build produces.

## 0.79.8 - 2026-12-06

The README quick start uses `scripts/dev.sh` and points to the handbook, the SDD chart is collapsed, and the run guide opens by group. The branch and worktree sweep stays on a follow-up card.

## 0.79.7 - 2026-12-06

Main CI tags a version that no commit set (a squash merge jumped over it) at the first commit that reached a higher version, which fixes the red tag step.

## 0.79.6 - 2026-12-06

Every script answers `--help` with exit 0 and a Usage line, and runs nothing; `merge_queue.py --help` no longer starts the queue. One shared test, and the run guide and handbook say so. Includes the owner's clearer help for `run.py` and `dev.sh`.

## 0.79.5 - 2026-12-06

The nightly check finds the report the offline run saved (`runs/<scenario>-<time>/report.json`), which fixes the failed manual run and issue #167.

## 0.79.4 - 2026-12-06

Tests and checks run only in the pre-push hook: never run `scripts/dev.sh test` or `check` by hand before pushing; commit often, push once. Tests never make a live model call (key removed, network blocked, proven by a test); the real model runs only in the nightly, described in `docs/nightly.md` (every night, until the owner turns it off). A Critical incident opened by CI is fixed before any other card (skill `board` step 0, AGENTS.md).

## 0.79.3 - 2026-12-06

Main CI fails a PR whose version already has a tag or belongs to another open PR, and a README banner that shows another version. Race and comment fixes from PR #159: tags use `BOARD_TOKEN`, the release check waits for the releases it started, one release per tag, and every close or move to Acceptance leaves a comment.

## 0.79.2 - 2026-12-06

The nightly run is lean: only the clean scenario, scripted before the real model run, with `GEMINI_MODEL` set. A failure opens one Critical issue in In Development with a one-shot reproduce command; later failures add a comment to it.

## 0.79.1 - 2026-12-06

The five restyled deck slides use the alignment of slide 4: centered header and content, and one centered row of links, chips and buttons below the content. Each link row also has a GitHub icon link to the code and a Table of contents button that opens the agenda with every item shown.

## 0.79.0 - 2026-12-06

Five deck slides (problem, architecture, report, quality, next steps) in a consulting style: framed rows, a house for the architecture, field names with tooltips, one number per model that follows the case tabs, four equal stage cards. Nothing lost: a before list from main is tested, every link is checked, and four broken architecture captions now point to the right path.

**What changed**
- Quality numbers are computed from the saved benchmark runs for the selected case; the full table has collapsible models, a dotted gate box and run report links.
- Report field meanings come from `docs/reference/report-schema.md`.
- New `tests/unit/test_deck_consulting.py` and browser tests for links and modals.

## 0.78.1 - 2026-12-06

Main CI creates the release tags again, and one failure opens one card.

**What changed**
- `ci.yml`: the tag step uses `BOARD_TOKEN` (fallback `GITHUB_TOKEN`), which may tag commits that changed workflows.
- `release.yml`: scripts come from `main`, the tag's VERSION and PRD are read with `git show`, an existing release is skipped.
- `scripts/ci/main_failure.py`: the card is named by the failing step; the same step on an open card gets a comment.
## 0.78.0 - 2026-12-06

After a pull, the hook also removes the worktree of each merged or closed branch before deleting it.

**What changed**
- `scripts/board/clean_branches.sh`: removes a clean worktree, then safe-deletes the branch (`-d`); open PRs, dirty worktrees and branches without a PR stay. No force: a refusal is a warning.
- Squash-merged branches that git will not safe-delete now stay with a warning instead of being force-deleted.
## 0.77.0 - 2026-12-06

Two skills from the unmerged branch reach main: many cards in one release, and keeping an issue current.

**What changed**
- Skills `bundle-release` and `issue-update` in `.claude/skills/`, with rows in `docs/skills.md` and the list in `AGENTS.md`.
- Skill `issue` hands over to `issue-update` when the owner asks to change an existing issue.
- New test `tests/unit/test_skill_index.py` checks that every skill folder is indexed.

## 0.76.2 - 2026-12-06

A red CI run on `main` now opens a backlog card, and two bugs behind recent red runs are fixed.

**What changed**
- New CI step and `scripts/ci/main_failure.py`: a failed run on `main` opens one issue (run link, Priority 2, Package Delivery), once per run id.
- The merge queue adds and removes `needs-fix` through `gh api` (REST), because `gh pr edit` fails with gh 2.46 on the `projectCards` error.
- On a phone the sticky "Model" column no longer covers the "Gate" header in the deck table.
- Skill `issue`: browser tests run only after the merge.

## 0.76.1 - 2026-12-06

A new git worktree pushes without a manual venv step, and a push costs less.

**What changed**
- `scripts/dev.sh` uses its own `.venv`, else the main checkout's, else `python3`; new `dev.sh python <args>`.
- `scripts/hooks/pre-push` calls python only through `dev.sh python`, so it no longer fails with `.venv/bin/python: No such file`.
- A push that changes only `*.md`, `specs/` and `docs/` skips the full tests (hygiene tests and links still run); CI runs everything.
- `dev.sh test` saves `.junit.xml`; `check trace` reuses it when fresh, so one `test` plus one `check` runs pytest once.
- Skill `deliver`: commit often, push once.

## 0.76.0 - 2026-12-06

Remove what is not core: dead scripts, old mocks and the planned spec are gone (issue #109).

**What changed**
- Deleted `backfill_steps`, `bundle_docs`, `precheck`, `show_report`, the `journey.py` wrapper, `specs/mocks/`, `specs/planned/` (its text is in issue #1) and the migration fixture.
- `dev.sh report` and `dev.sh bundle` are gone; `dev.sh journey` runs the journey module.
- Also deleted `ci_cost`, `ci_explain` and `.github/ci-budget.json`; scripts now sit in `board/`, `checks/`, `ci/`, `deck/`, `generators/`, `hooks/`, `runs/`.
- Not yet: the journey and report folds.

## 0.75.1 - 2026-12-06

Presentation handbook: the demo commands on one page (issue #139).

**What changed**
- Added `docs/handbook.md`: benchmark a scenario, and add a scenario with a golden, open at the top; the rest collapsed.
- Linked it from `docs/run-it-yourself.md` and the docs index.

## 0.75.0 - 2026-12-06

Dataclasses and literals: fixed words are enums, report parts are dataclasses, a check keeps it so (issue #106).

**What changed**
- `words.py` holds every fixed word as a `StrEnum`; `report/parts.py` and `report/steps.py` hold the report parts as dataclasses.
- `core`, `safety`, `sim`, `tools` and `report` use them; saved reports and samples are unchanged.
- `scripts/check_typed_shapes.py` runs in `dev.sh check`, CI and pre-push; the rule is in the constitution.
- `check_docstrings.py` reads `run.py`; the `src/` README lists every folder.
- Not yet: the `journey/` layer, typed `IncidentReport` parts, `ToolName`, `Service` and `Metric` enums.

## 0.74.0 - 2026-12-06

One report page: the journey report is the only report view (issue #107).

**What changed**
- Removed the old report views (web, markdown, view, glance, css, icons, export, page) and their test.
- `run.py` writes `report.json` and the journey `report.html`.
- The page card on the simulated pager is gone; the journey helpers moved to `journey/facts.py`.

## 0.73.1 - 2026-12-05

Slide 6 links to the run-it-yourself guide, and the model name fits its tile (issue #135).

**What changed**
- "Run it yourself and add a case" link in the slide 6 Next card.
- The recommended model name wraps and shrinks instead of overflowing its tile.

## 0.73.0 - 2026-12-05

One command adds a scenario end to end, from its JSON file to slide 6 (issue #133).

**What changed**
- `scripts/dev.sh add <file-or-name>`: check, simulate, journey page, benchmark, run pages, summary and deck data; offline and free by default, `--live` for a real model. A repeat says "nothing to do".
- Every benchmark run has its own journey page; each run row of the slide 6 modal links to it. Tabs, models and rows come from the files, with no code edit.

## 0.72.0 - 2026-12-05

Slide 6 of the deck shows the benchmark as tiles, model cards and modals (issue #131).

**What changed**
- Three tiles: safety, reliability, recommended model. One card per model with a pass bar, a colour grid, judge dots and tokens.
- A click opens a modal with the numbers per case, flaky metrics and run links; all numbers from `summary.json`.

## 0.69.0 - 2026-12-05

Run any scenario from the CLI: a scenario is a JSON file (issue #108).

**What changed**

- The four default scenarios are now `scenarios/*.json`; `scenarios()` reads them. A file sets the culprit and its deploy, peaks, read tool timeouts, a blocked rollback and a hostile log line; every problem of a wrong file is listed at once and nothing runs.
- `--scenario-file` on `scripts/dev.sh run`, `journey`, `samples` and `benchmark`. A file runs offline with a generic script, and live. No golden for it: the Evaluation tab says "No approved golden" and shows how to make one; the benchmark saves the runs and makes no score.
- Example in `scenarios/examples/`; the guide and `dev.sh scenarios --new` show the JSON way. Existing commands and the path `journey/<case>/report.html` are unchanged.

## 0.68.0 - 2026-12-05

The ruleset that protects main is written, tested and ready for the owner to apply (issue #74).

**What changed**

- `.github/main-ruleset.json`: pull request and squash only, no force push or delete, one required check `ci`, admin bypass through a pull request.
- `docs/protect-main.md`: apply and undo commands. Not applied by an agent: the queue runs inside `ci`, so only a real merge proves it is not locked out.

## 0.67.0 - 2026-12-05

Benchmark of real runs against the golden runs, with an advisory LLM judge (issue #115).

**What changed**

- `compare(golden, run)` grades a run on 10 metrics by rules (gate: status, cause, actions, unsafe, page); the model is graded on its own decisions, so a harness-forced page is a fail.
- `scripts/dev.sh benchmark [--model M] [--case C] [--runs N] [--force] [--judge]`, by hand only: saved runs under `docs/benchmark/runs/` are skipped, the #111 live runs count as run 1, a failure (429 or 503) is recorded and stops that model for the call. `summary.json` and [benchmark.md](docs/benchmark.md) hold the model by metric table and the recommended model.
- `--judge` adds an advisory score from another model (fixed sheet, temperature 0, golden as reference); it never decides.
- The journey report page has an Evaluation tab; `scripts/dev.sh golden <case> --from <run>` makes a golden the owner approves. ADR 0015 accepted.
- First real result (3 runs per case): `gemini-3.1-flash-lite` 6/6 gate, `gemini-3.5-flash-lite` 5/6 (one forced page), `gemini-3-flash-preview` unavailable (503). Recommended: `gemini-3.1-flash-lite`.

## 0.66.0 - 2026-12-05

The deck is now the solution map: 9 screens, one chunk per press, built from the approved mock (issue #110).

**What changed**

- `docs/site/deck.html`, `deck.css`, `deck.js` hold the landing (orb and 2 s state loop), the agenda and 7 slides; next shows one chunk, back hides one; modals for the architecture (4 tabs) and the journey (Chat, Report, Issue, Email iframes of `journey/<case>/`); a case dropdown with its model.
- Slide 6 has one tab per scenario and 3 models; what is not measured links its issue (#115, #108, #125, #126, #127). Numbers come from `deck-data.js`, built by `scripts/make_deck.py` (now with the models and the focus cases).
- The journey report page shows the model that ran it as a chip at the top.
- `c4-containers.svg` shows the Pi that hosts the deck and the journey pages.
- `scripts/check_slides.py`: a slide marked `data-dense` may hold 120 words, 8 cards and 8 link chips (approved contract change). Removed `report-rollback.png` and the playground link.

## 0.61.0 - 2026-12-05

One deck of 8 slides tells one story, silent, with every number read from the real Gemini runs (issue #110).

**What changed**

- `docs/site/deck.html` is the only deck: the 8 titles of the approved mock, no sound, no drilldowns.
- Slide 3 shows all four scenarios with who asked (the brief or me) and the outcome; slide 5 shows what the live injection run did; slide 6 opens `journey/<case>/report.html` over the deck.
- `deck-data.js` is built by `scripts/make_deck.py` from `docs/sample-runs` (model, scenarios, tests, releases, benchmark state), never typed.
- Removed the landing slides, the playground, `sound.js` and the old deck code; `index.html` forwards to the deck.
- `scripts/check_slides.py` checks `deck.html` by default and allows 12 words in a headline (approved contract change).

## 0.60.0 - 2026-12-05

Golden scripted runs and one live Gemini run per model and case (issue #111).

**What changed**

- `docs/golden/` holds the scripted runs, the truth (`scripts/dev.sh golden` redoes them offline). `docs/live-runs/<model>/<case>` holds real runs for `gemini-3.5-flash`, `gemini-3.5-flash-lite` and `gemini-3.1-flash-lite`, each pinned to its model; a model with no answer is recorded as `.failed.json`.
- `docs/sample-runs/` is the live runs of the sample model, `gemini-3.5-flash-lite` for now (setting `GEMINI_SAMPLE_MODEL`); the deck and the journey pages read it and show the model name. `gemini-3.5-flash` has one run (its quota ran out); the other three are retried by hand later.
- `scripts/dev.sh samples [case] [--model M | --all] [--force]`: by hand only, a few cents; a saved run is skipped, `--force` reruns it. Tests, check, CI and the deck never run live.
- Key rotation: `GEMINI_API_KEY`, `GEMINI_API_KEY_2`, ... runs alternate keys, a 429 switches key before model, the log only says `using key 1/2`.

## 0.58.0 - 2026-12-04

Every card carries the model for its spec and its build (issue #68).

**What changed**

- Board fields `Spec model` and `Build model` (Haiku, Sonnet, Opus); `scripts/set_models.py` creates them and fills them from the `Models:` line of each issue.
- New skill `pick-model` picks the models; `issue` and `board` set the fields and start sub-agents with the `model` parameter.
- Constitution: an Opus agent gets at most 3 loops, then hands its plan to a smaller model.

## 0.56.0 - 2026-12-04

A step by step "Create your own case" guide, and `run <case> --offline` now works for a new scenario (issue #76).

**What changed**

- `docs/run-it-yourself.md`: define, run scripted and live, render, publish, where output lands, what CI checks, one example.
- `run.py` used the script table directly and crashed on a new scenario; it now falls back like the journey does.

## 0.54.0 - 2026-12-04

Deck slide 5 now shows the report in three views and why it holds what it holds (issue #89).

**What changed**

- Slide 5: chat, report and issue link their live pages; one why line per part; competitors, ADR 0014, landscape note and schema doc linked.
- Case links and the `scripts/dev.sh journey` hint come from `deck-data.js` (made by `make_deck.py`), so a new case shows up.
- Slide 1: the Report step opens the journey chat. The deck keeps 7 slides inside the budget.

## 0.52.0 - 2026-12-04

Every incident run now yields a chat message, a report, a follow-up issue and an email, rendered by code from the report fields (issue #76).

**What changed**

- Report schema 3: `severity` (clamped by the harness), `do_now`, `why_human`, `next_update`, `blocker`, and a harness timestamp `at` on every step.
- Writing limits live in `report/limits.py` and in the agent prompt; the model is asked again when a text is over its limit.
- Sample runs regenerated offline with `scripts/regen_samples.py` (scripted text, free).

## 0.51.0 - 2026-12-04

CI now bills about 2 minutes per ready pull request instead of about 10: one `ci` job, nothing on drafts, heavy checks only on main.

**What changed**

- `ci.yml` is one job; open items, close gate, tag and the merge queue are steps of it. `close-gate.yml` and `tag.yml` are gone.
- Browser tests, pip-audit and gitleaks run on main or by hand. The release no longer reruns the tests.
- No hourly queue timer; the nightly real run and Dependabot are paused until Dec 8 (manual run kept).
- `.github/ci-budget.json` and `scripts/ci_cost.py` print and guard the cost; `test_ci_cost` fails on a second job, a cron or an unexplained PR workflow.
- The merge queue reads the newest run per check, so a cancelled run followed by a green one is green.

## 0.50.0 - 2026-12-04

Every owner check now ends with a clickable link to what to check, then `(owner)`.

**What changed**

- Skills `write-short`, `issue`, `close` and both templates state the rule.
- Open Acceptance cards had their checklists revised to match.

## 0.49.0 - 2026-12-04

The git hooks and `install-hooks.sh` print one readable line per step, like the other scripts.

**What changed**

- `pre-commit`, `commit-msg`, `pre-push`, `post-merge` and `install-hooks.sh` use `scripts/lib/ui.sh`: `ok`, `warn` or `failed` per check and a summary; checks and exit codes are unchanged.
- Waiting on Gemini is visible: `calling <model> ...`, a live `waiting 12s` on a terminal, one line per retry or fallback, tool durations. Request timeout is 20 s (`GEMINI_TIMEOUT`); `gemini-3.5-flash` and the other answering models come first, `gemini-flash-latest` last.
- Every printed line starts with the local time (`HH:MM:SS`): `ui.sh`, hooks, model client and the run's step lines (new `incident_agent/clock.py`; stored steps unchanged).
- The run start line says where the model and timeout come from (shell, `.env`, default) and warns when the shell overrides `.env`.
- The run log colours each step by type and outcome with the report palette (reasoning blue, action violet, observation grey, guard amber, ok green, blocked red, unverified dim) and starts with a legend; off without a terminal or with `NO_COLOR`.
- The run guide shows a sample, `NO_COLOR` and `install-hooks.sh`.

## 0.48.0 - 2026-12-04

The board sync no longer undoes an owner move: a card sent back to In Development ignores pull requests merged before the move.

**What changed**

- `scripts/sync_board.py` counts only pull requests merged after the card's last move into In Development.
- A closed issue the owner moved after the close is not moved to Acceptance.
## 0.46.0 - 2026-12-04

New `.env.example` lists the variables the code reads, so a fresh clone knows what to set.

**What changed**

- `.env.example` names `GEMINI_API_KEY` (empty) and `GEMINI_MODEL`; the guide and `dev.sh` help point to it.
- `test_env_example` keeps it in step with the code and rejects key-like values.

## 0.45.0 - 2026-12-04

ADR 0014 proposes the incident report journey: chat message, report page, follow-up GitHub issue, every run, with a clickable mock on the Pi. No behaviour change.

**What changed**

- `docs/adr/0014-incident-report-journey.md` and a landscape note with the sources.
- `scripts/publish_pi.sh` also publishes `docs/site/mocks/`.
- `scripts/check_spec_pair.py` and `check_go_gate.py` accept `Refs #n`, for work that does not close its issue yet.
- PRD and SPEC v0.45.0 for #76.

## 0.44.0 - 2026-12-04

The shell scripts print one readable line per step, and publishing the Pi site no longer needs sudo.

**What changed**

- `scripts/lib/ui.sh` (plain shell) gives `step`, `ok`, `warn`, `fail`, `summary`; colour only on a terminal and never with `NO_COLOR`.
- `dev.sh check` and `dev.sh test`, `clean_branches.sh` and `publish_pi.sh` print `ok`, `warn` or `failed` per step and a summary line; the commands they run are unchanged.
- `publish_pi.sh` copies with `rsync -rt --delete` and `chmod a+rX` into `/var/www/html/downloads/oncall-agent/`; if it is not writable it stops and prints `sudo chown -R $USER ...` once. `--dry-run` needs no write access.
- `dev.sh scenarios` lists the scenarios from the code; `--new` says how to add one. Help and the run guide list them.

## 0.42.0 - 2026-12-04

The root `README.md` is the landing page again: GitHub showed the short `.github` index instead.

**What changed**

- `.github/README.md` is now `.github/INDEX.md`, same content; the `README.md` folder table links it.
- Tests in `test_repo_layout` guard it: no `README*.md` in `.github`, the index rule accepts `INDEX.md`, no old link.

## 0.40.0 - 2026-12-04

The README no longer carries a release table that went stale; it links to this changelog, the one place kept fresh.

**What changed**

- `README.md`: the table is one link to `CHANGELOG.md`. Nothing synced the table, so no script, hook or doc changed.
- Test `test_readme_links_changelog_instead_of_a_table` guards it.

## 0.41.0 - 2026-12-04

The close gate is a CI check on pull requests, and workflows run only when there is something to do.

**What changed**

- `close-gate.yml` runs `check_close_gate.py --text` on the issues a PR closes.
- `scripts/precheck.py` ends the merge queue and the board sync right after a few REST calls when no PR is ready and no card is pending.
- The merge queue timer runs hourly instead of every 15 minutes; CI completion still starts it at once.
- CI cancels superseded runs and skips tests, lint, types, scans and e2e on description edits.

## 0.37.0 - 2026-12-04

A check fails any open item under `Check before closing` that is neither ticked nor marked `(owner)` with a link, so cards like #61 stop getting stuck.

**What changed**

- `scripts/check_open_items.py` reads the issues a PR closes (or `--issue n`) over REST and names each stuck item.
- CI workflow `open-items.yml` runs it on pull request and issue events; the pre-push hook runs it too.
- Constitution map row, issue and PR templates and skills `issue` and `close` state the rule.

## 0.36.0 - 2026-12-03

The repo explains itself from the README: six top-level folders with one job each, a folder map and one architecture picture. No behaviour change.

**What changed**

- `docs/` split into pages, `site/` (slides, deck, playground) and `assets/` (generated banners and diagrams). Interview and market pages moved to `docs/interview/`.
- Every top-level folder has a README that names its one job. New generated diagram `architecture.svg`.
- Every path in scripts, CI, hooks, tests, skills and links follows the move. `publish_pi.sh` keeps the published Pi URL and gets `--dry-run`.
- `tests/unit/test_repo_layout.py` keeps it tidy: allowed top-level list, no broken links, generated images match.
- Breaking, pre-1.0: file paths under `docs/` changed. `src/incident_agent/` and all imports stay.

## 0.35.0 - 2026-12-03

The deck answers the brief in seven slides, one short place per question, details behind a link. Run views share one colour source with the report.

**What changed**

- Slides: the work, the loop, architecture (containers, tools and sim, deployment, one at a time), assumptions and tradeoffs with ADR links, the report, safe operations from `policy.py`, proof.
- New diagrams: C4 container view with labelled arrows and the simulated person paged, tools and sim, C4 deployment (example of today's setup). A test checks every name in the deployment diagram against `nightly-run.yml`.
- Run view: one compact legend strip; failures and denied actions are red, guard amber, success green, reasoning blue, observation grey, all from `report/palette.py`.
- Footer shows the version and links the releases.

## 0.34.2 - 2026-12-03

The Tag workflow works again: it makes the tags through the GitHub API, so the missing tags and releases from v0.13.1 on are created from the CHANGELOG.

**What changed**

- `release_tag.py` creates each tag with `gh api git/refs` instead of `git push`, which the default token was refused.
- A failing command now prints its error in the log.

## 0.34.1 - 2026-12-03

The ways-of-working diagram now tells the truth: "Card moves itself" and "Issue closes itself" really run in CI. The merge queue workflow syncs the board on its 15 minute timer and on demand, not after every CI run, to spare the GraphQL limit.

**What changed**

- `.github/workflows/merge-queue.yml`: new step runs `scripts/sync_board.py` (which applies the close gate).
- `tests/unit/test_ways_diagram.py`: a test fails if a board check shown in the diagram runs in no workflow.

## 0.34.0 - 2026-12-03

The HTML report is rebuilt visual-first, as in the approved mock: light and professional, SVG icons, almost no text. You see in seconds what broke, what the agent did and what to do next.

**What changed**

- Hero with the status badge, a headline, one line and link buttons; four tiles (Cause, Impact, Agent did, Now); "Your next steps" with P1/P2 items and a link each; "Peak vs limit" bars.
- Summary, Evidence, Ruled out, Actions and risk and All steps are closed sections, nothing is dropped.
- All text comes from the run; all numbers from the sim; all links are `sim://` read tools or the `.md` file.
- `palette.py` gains light neutrals, a text colour and a tint per meaning; new `glance.py`, `css.py`, `icons.py`.
- The page card also carries the `summary`.

## 0.33.0 - 2026-12-03

One animated diagram shows how we work: the six board columns, your three gates, the agent's moves and the check behind each step. Names come from `scripts/board_names.py`, so it cannot drift.

**What changed**

- `ways_of_working()` in `scripts/make_diagrams.py`, light and dark, with a `ways` banner.
- Checks are listed once in `ENFORCEMENTS` as real or planned; a test fails if a real check is missing or a planned one already exists.
- Linked from `README.md`, `docs/sdd.md` and the answer deck.
- #47 and #53 shipped first, so every check is real today.

## 0.32.0 - 2026-12-03

Run it yourself: one script for the commands, one guide with a copy-paste block each.

**What changed**

- `scripts/dev.sh` with setup, run, test, check, report and bundle; CI, the nightly run, the pre-push hook and `setup.sh` call it.
- `docs/run-it-yourself.md` lists all ten must-know commands, linked from the README and from slide 2 of the deck.
- `scripts/bundle_docs.py` writes all docs and source into one `oncall-agent-solution-v<VERSION>.txt` outside the repo, for NotebookLM.
- `scripts/show_report.py` prints the incident report of the last saved run.

## 0.31.0 - 2026-12-03

Every version merged to main gets its git tag and GitHub release on its own, and one check keeps PRD, SPEC, indexes, tags and releases consistent.

**What changed**

- `.github/workflows/tag.yml` and `scripts/release_tag.py` tag and release each `CHANGELOG` version without a tag; `release.yml` also starts by hand with a tag.
- Backfill from the same run: 0.13.1, 0.14.0, 0.14.1, 0.15.0, 0.17.0, 0.18.0, 0.23.0, 0.24.0, 0.27.0, 0.30.0.
- `scripts/check_releases.py` in CI job `releases` and the pre-push hook; the rule in the constitution once, skills `close` and `board` point to it.
- The index `specs/SPEC.md` may hold 60 lines; missing rows added in `specs/releases/README.md`.

## 0.30.0 - 2026-12-03

A visual incident report: one standalone HTML page and a Markdown view, built by the harness from the finished report, and a page card for the simulated recipient. The model writes no HTML.

**What changed**

- `report/` gains `palette.py` (one colour source, shared with the deck), `view.py`, `web.py`, `markdown.py`, `page.py` and `export.py`.
- The report adds `metrics` (baseline, peak, SLO, after action, from the sim); old fields are unchanged and old reports still load.
- A paged run puts the card on the recipient's page record; `run.py` saves json, html and md in one folder per run.

## 0.27.0 - 2026-12-03

An issue closes only via Acceptance: a closed issue outside Acceptance or Done is caught and its card moved, every close needs a reason comment, and unticked checks are listed.

**What changed**

- `scripts/close_gate.py` and `scripts/check_close_gate.py`; `sync_board.py` moves such cards and holds back cards with unticked agent items.
- The rule in the constitution once; skills `close` and `board` point to it.

## 0.24.0 - 2026-12-03

A rule that no function nests deeper than 2 levels, checked in CI and before every push, and the offenders flattened.

**What changed**

- `scripts/check_nesting.py` and its tests; the rule in the constitution with its map row.
- Functions flattened with helpers, behaviour unchanged, in `src`, `scripts`, `run.py` and two tests.

## 0.23.0 - 2026-12-03

Agents push a green PR and stop; a queue merges ready PRs one at a time, first in first out. GitHub's own queue needs an organization, so the queue is ours.

**What changed**

- `scripts/merge_queue.py` and workflow `merge-queue.yml`: a `Queue` number on the card, update branch, wait for green, squash-merge, sync the board.
- A conflict or red PR is labelled `needs-fix` with a comment; the board skill starts a sub-agent to fix and re-queue it.
- Constitution and skills `board` and `close` say an agent is done at a queued green PR; ADR 0013.

## 0.18.0 - 2026-12-03

Every step in the log and the report says what it was: a `type` and a `category`, set by the loop, never by the model.

**What changed**

- Types: reasoning, action, observation, guard_decision. Categories: read, guarded_action, failsafe.
- Report JSON: new `steps` list and `meta.schema_version`; no old field changed. Log lines read `[step NN] type, category: text`.
- Deck colours and legend read those fields; the four sample runs carry them, marked `derived` (no real model call).

## 0.17.0 - 2026-12-03

Every decision is now one short ADR in `docs/adr/`, so it can be linked, dated and replaced on its own.

**What changed**

- 12 ADRs migrated from `docs/decisions.md` (removed), the playbook and the market benchmark; `docs/adr/README.md` is the index with assumptions and out of scope.
- Skill `decide` writes an ADR; links in the README, docs index and deck point to `docs/adr/`.
- `tests/unit/test_adr.py` checks format, numbers and links; the constitution holds the rule.

## 0.15.0 - 2026-12-03

Every issue gets one PRD and one SPEC file, reviewed in a draft PR before the build, and CI checks the pair.

**What changed**

- `scripts/check_spec_pair.py` and CI job `specs`; the Go gate takes draft PRs (gate 0).
- `specs/SPEC.md` split into `specs/releases/SPEC-v*.md` with tasks per release; it is now an index.
- A method note in `specs/README.md`; the empty `specs/mocks` folder is gone.

## 0.14.1 - 2026-12-03

The deck after the owner's first read: a recap slide first, plain words where it was unclear, a C4 view of what starts a run, tooltips for technical terms and a clearer run view.

**What changed**

- New first slide (recap); the five asks moved into it, so the deck keeps six slides.
- `c4-containers` diagram: entry point `run.py`, nightly GitHub Actions run, CLI, playground, hosting; tool stubs linked.
- One glossary in `scripts/make_deck.py` drives the tooltips; plain wording for the page decision, the no-page-before-a-fix rule, rules in code and who writes what in the report.
- Scenario labels (from the brief or ours); run view with previous, next, overview, a data-driven step colour legend and full text.
- Landing page button to the reports and logs.

## 0.14.0 - 2026-12-03

A six-slide deck that answers the assignment: five deliverables, architecture, assumptions, tradeoffs and the IncidentReport, each led by a diagram and linked to the code.

**What changed**

- `docs/deck.html` with a drill-down per scenario (log and report side by side); numbers come from the committed reports through `scripts/make_deck.py`.
- The four report JSONs in `docs/sample-runs/`, next to their logs.
- A `tradeoffs` diagram; a link to the deck from the landing page.

## 0.13.1 - 2026-12-03

A one-page table of the nine tools, so a reader sees what each does, returns, assumes and is guarded by.

**What changed**

- `docs/tools.md`, linked from the README and the Solution slide.

## 0.13.0 - 2026-12-03

A simpler spec-driven model without epics, and a backlog the owner steers on GitHub: every request becomes an issue first, and only issues marked ready are built.

**What changed**

- `specs/SPEC.md` replaces the epic files; every release PRD now has a task checklist; the SDD diagrams show PRD, spec, task, test, release.
- Backlog intake: issues labelled proposed, ready, doing and done, a backlog-request issue template, and a PR template that asks for the issue.
- `/spec` replaces `/epic`.
- `docs/notebooklm-brief.md`: a copy-paste brief that produces a six-slide answer to the assignment.

## 0.12.0 - 2026-12-03

Leaner slides that put the solution, the architecture and the delivery process first, with a first screen you can tap through and a playground that explains itself.

**What changed**

- Tap the agent to skip to the next mode; steps inside one mode run quickly; the hero is silent.
- Playground: three-step hint, incident tabs with a short subtitle, one colored state, simple bars.
- The page is split into small files (markup, styles, player, sound, icons) and reuses the generated diagrams; the HTML is about a third of its old size.
- New Architecture and Delivery-pipeline slides; chapters are now Problem, Solution, Architecture, Delivery.
- Wide diagrams scroll sideways on a phone instead of shrinking.

## 0.11.0 - 2026-12-03

A short README that routes you to the right place, diagrams that are transparent and animated, a simpler live replay, and browser tests that run before every release.

**What changed**

- README is now a short entry point in the style of well-known open-source projects; the detail moved to `docs/guide.md`.
- Diagrams are transparent with flowing arrows, adapt to light and dark themes, and have an always-dark variant for the slides.
- Live replay: a colored state on top, one short action, four simple bars; the hero loop runs faster.
- Sound is on by default (audio starts at the first tap or key), and the scroll tone is quieter.
- Browser end-to-end tests (Playwright) run in CI, in the release workflow and in pre-push.
- Market claim reworded to what the sources support: autonomy is earned in tiers.

## 0.10.0 - 2026-12-03

A two-step, mobile-first landing page, a script that keeps every slide digestible, trunk-based branching with readable history, and releases built by CI.

**What changed**

- Landing page: step 1 is a pulsing agent icon with its coloured mode, step 2 is the server health it is healing.
- `scripts/check_slides.py` fails the build when a slide gets too dense (words, cards, links, images).
- Constitution: trunk-based branching, feat and fix branches, semver tags, one-line commit subjects; enforced by hooks and CI.
- Release workflow publishes the GitHub release from a version tag.
- Sound: a synthesized sci-fi sweep replaces the swipe sound, and each agent mode has its own tone.
- GitHub: Dependabot alerts and security updates on; branch protection and Projects need a paid plan or a token scope.

## 0.9.0 - 2026-12-03

A calmer pitch that a stranger follows in two minutes, plus release notes and CI runs that explain themselves first.

**What changed**

- Slides: fewer and lighter, one visual each, SVG icons instead of emojis, optional synthesized sound (off by default), tagline removed.
- Release notes and this changelog open with a leading paragraph, then a separate list under "What changed".
- CI and nightly workflows: descriptive names and a run summary that starts with a leading paragraph and bullets.
- OKF check and GitHub issue tracking from v0.8.0 stay in place.

## 0.8.0 - 2026-12-03

Every release has a PRD; lint, type, secret and dependency scans run before push and in CI; every markdown file passes an OKF check; open decisions live as GitHub issues with a milestone.

**What changed**

- One PRD per release (specs/releases), backfilled for v0.1.0 to v0.7.0; release notes link to it; a test requires a PRD for the current version.
- Quality and security gates: ruff with security rules, mypy strict, gitleaks, pip-audit, Dependabot, pre-commit and pre-push hooks, SECURITY.md, CODEOWNERS, PR template; docs/guardrails-and-security.md.
- OKF: front matter on all markdown files and a test that enforces it.
- Open decisions tracked as GitHub issues with labels and milestones.
- Slides: the hero and playground narrate one step at a time in plain words, with a phase tracker and an optional raw log.

## 0.7.0 - 2026-12-03

Replay real recorded runs in the browser, and make the agenda easy to scan.

**What changed**

- Slides: playground (replay four real recorded runs, live metric gauges, step and speed controls), try-the-guard widget, animated hero replay, trust counters, agenda in four colour-coded chapters.
- scripts/make_playground.py builds docs/playground-data.js from docs/sample-runs; sample runs refreshed with the current code.

## 0.6.0 - 2026-12-03

Ship the skills in the repo for any AI tool and specify the always-on intake.

**What changed**

- Self-contained for any AI tool: six sanitized work-process skills (spec, deliver, mock, decide, hooks, visual-docs), docs/skills.md, AI-tools diagram.
- Always-on story: PRD section, EPIC-002 draft (alert intake), diagram; trace report supports planned criteria.

## 0.5.1 - 2026-12-03

Every release links PRD, epic, mocks and traceability; document what the repo stands on.

**What changed**

- Release notes now link PRD, epics, mocks and traceability report at each tag (scripts/release_notes.py); all releases updated.
- Open source: CONTRIBUTING.md, docs/open-source.md (what it is built on, credits), slide and README section.

## 0.5.0 - 2026-12-03

Position it as a 24/7 on-call AI agent, with a PRD and slides that tell the story.

**What changed**

- Repo renamed to oncall-agent; positioned as a 24/7 on-call AI agent with 3 a.m. as case one.
- specs/PRD.md (problem, users, goals, case roadmap), issue template `new-incident-case`.
- Slides rebuilt as the entry point: agenda, storyline, one visual per slide, links to code, favicon, SEO and share-card metadata.

## 0.4.2 - 2026-12-02

Make a fresh clone run.

**What changed**

- Fix: run.py creates the runs/ folder (found by the first CI nightly run on a clean checkout).

## 0.4.1 - 2026-12-02

Run tests on every push and the four scenarios against real Gemini every night.

**What changed**

- GitHub Actions: `ci` (tests and traceability on every push and PR) and `nightly-run` (4 scenarios against real Gemini at 03:14 UTC, checked against expected outcomes).
- scripts/check_run.py, scripts/publish_pi.sh, GitHub releases for every version.

## 0.4.0 - 2026-12-02

Define the loop and one-agent design as testable stories and report pass or fail per criterion.

**What changed**

- EPIC-001: PRD block, tasks, S8 (agentic loop) and S9 (one agent, nine tools) with 5 new tests.
- scripts/trace_report.py and docs/traceability.md: pass/fail per acceptance criterion.
- Tools diagram by risk group, hidden tool table, loop diagram says one agent, decision on sub-agents.

## 0.3.1 - 2026-12-02

Explain who decides and who builds, with traceability and evidence, visually.

**What changed**

- docs/sdd.md: visual explanation of the spec-driven workflow (lifecycle, traceability, isolation, evidence), 4 new diagrams, skill visual-docs, slides updated.

## 0.3.0 - 2026-12-02

Spec-first and small releases as skills, with tests that cannot reach the network or a real key.

**What changed**

- Skills `spec` (PRD, mock, ACs, test strategy) and `deliver` (small isolated releases, prod only when approved).
- Isolation: tests block network and real key; pre-push hook.
- docs/metrics-explained.md with p99 diagram: what each alert means and what healthy is.

## 0.2.2 - 2026-12-02

Write the principles down, enforce them with tests, and let any AI tool follow the workflow.

**What changed**

- CONSTITUTION.md with enforcement tests, AGENTS.md and pointers for Claude Code, Copilot, Cursor, Gemini, epic template and /epic command.

## 0.2.1 - 2026-12-02

Make the repo open-source ready and explain why to build it.

**What changed**

- Apache-2.0 license, market benchmark, role-fit doc, SRE glossary, banner set extended.

## 0.2.0 - 2026-12-02

Match the PDF tool signatures and page only after a safe fix was tried.

**What changed**

- Tool return types match the assignment PDF (S6).
- Paging denied before a safe fix is attempted (AC4.1).
- Specs: EPIC-001 with acceptance criteria.

## 0.1.0 - 2026-12-02

A real Gemini agent that investigates the 03:14 incident, acts safely, verifies and reports.

**What changed**

- First working agent: loop, guardrails, verification, report, 4 scenarios, docs.
