---
type: Spec
title: SPEC v0.36.0 Tidy repo structure
release: v0.36.0
version: 0.36.0
issue: 2
prd: PRD-v0.36.0.md
status: done
---
# SPEC v0.36.0: Tidy repo structure

**Issue:** [#2](https://github.com/murilobellatini/oncall-agent/issues/2) | **Version:** 0.36.0 | **PRD:** [PRD-v0.36.0](PRD-v0.36.0.md)

An architect should see the whole repo from one map: few folders, one job each. Moves only, no behaviour change. Format: `**AC-id** text. *Test: `file`*`.

Model recommendation: Sonnet, medium effort. Mechanical moves and path fixes, the tests give the safety net.

## Test strategy

- Unit tests only, in `tests/unit/test_repo_layout.py`: they read `git ls-files`, no network, no cost.
- The full suite and `scripts/check_links.py` stay green after every step (3 small PRs or 3 commits, each green).
- `scripts/publish_pi.sh` is a dry check by test (paths exist); the real publish stays with the owner.

## Acceptance criteria

### TD1 Few folders, one job each
- **AC-TD1.1** Given the tracked files, when the top-level entries are listed, then they are all in the allowed list in the test (6 folders, root files, dotfiles). *Test: `unit/test_repo_layout`*
- **AC-TD1.2** Given each top-level folder, when it is listed, then it has a `README.md` whose first line says its one job. *Test: `unit/test_repo_layout`*
- **AC-TD1.3** Given `docs/`, when its direct files are counted, then at most 25 remain (pages only; site and images live in subfolders). *Test: `unit/test_repo_layout`*

### TD2 Nothing breaks
- **AC-TD2.1** Given the move, when `scripts/check_links.py` runs on all Markdown, then 0 links are broken. *Test: `unit/test_repo_layout`*
- **AC-TD2.2** Given every path named in `scripts/`, `.github/`, hooks, `pytest.ini`, `mypy.ini` and `ruff.toml`, when checked, then each exists. *Test: `unit/test_repo_layout`*
- **AC-TD2.3** Given `scripts/publish_pi.sh`, when its source paths are read, then every file exists and no `docs/reference` is copied. *Test: `unit/test_repo_layout`*
- **AC-TD2.4** Given the move, when the full suite runs, then it is green with no test changed except paths. *Test: `unit/test_repo_layout`, `pytest -q`, CI*

### TD3 One map
- **AC-TD3.1** Given the README, when read, then it holds the folder map, one architecture picture and one entry line per audience (reviewer, developer, AI tool). *Test: `unit/test_repo_layout`*
- **AC-TD3.2** Given `AGENTS.md` and `docs/README.md`, when read, then every path they name exists. *Test: `unit/test_repo_layout`*

### TD4 Generated images
- **AC-TD4.1** Given `scripts/make_banners.py` and `scripts/make_diagrams.py`, when run, then they write to `docs/assets/` and the files match the committed ones. *Test: `unit/test_repo_layout`*
- **AC-TD4.2** Given the architecture picture, when generated, then it names the 6 folders and the 6 layers. *Test: `unit/test_repo_layout`*

## Mock

### Before (root: 11 folders and files you must open to understand)

```
.
├── README.md  CONTRIBUTING.md  SECURITY.md  AGENTS.md  CLAUDE.md  GEMINI.md ...
├── run.py  setup.sh  runs/  mypy.ini  pytest.ini  ruff.toml
├── docs/        44 loose files: pages, slides, deck js/css, images, banners/, diagrams/
├── scripts/     35 files: checks, generators, publish, hooks
├── specs/       PRD, spec, 70 release files, mocks, planned
├── src/incident_agent/   core llm tools safety report sim
└── tests/       unit scenarios e2e
```

### After (6 folders, one job each)

```
.
├── README.md            the map, by audience (reviewer, developer, AI tool)
├── AGENTS.md  CONSTITUTION.md  CONTRIBUTING.md  SECURITY.md  CHANGELOG.md  VERSION  LICENSE
├── run.py               entry point (kept, one command to run)
├── src/incident_agent/  THE PRODUCT: core llm tools safety report sim
├── tests/               PROOF: unit scenarios e2e
├── specs/               WHAT and WHY: PRD, SPEC, releases, mocks
├── docs/                EXPLAIN
│   ├── (pages)          architecture, guide, tools, sdd, adr/, reference/ ...
│   ├── site/            slides, deck, playground (what the Pi serves)
│   └── assets/          banners/, diagrams/, icons, og.png (generated)
├── scripts/             TOOLING: checks, generators, hooks, publish
└── .github/             CI, templates
```

Config files (`mypy.ini`, `pytest.ini`, `ruff.toml`) stay in the root: the tools expect them there.

### Architecture picture (generated, in the README)

One SVG, three bands, top to bottom: **Decide** (specs, owner gates) feeds **Build** (src: core, then llm, tools, safety, report, sim; arrows point down only), proven by **Prove** (tests, CI, scripts checks). Docs sits to the side as "Explain". Same style as `docs/assets/diagrams/overview.svg`, made by `scripts/make_diagrams.py`.

## Moves and what must keep working

| Move | Must keep working |
|---|---|
| `docs/{index,deck}.html`, `*.js`, `*.css`, `og.png`, icons to `docs/site/` | `scripts/publish_pi.sh` copy list, `make_deck.py`, `make_playground.py`, `bundle_docs.py`, `tests/e2e` |
| `docs/banners`, `docs/diagrams` to `docs/assets/` | `make_banners.py`, `make_diagrams.py`, `check_slides.py`, README image links, slides |
| interview and market pages to `docs/interview/` | `docs/README.md` index, links in README and ADRs |
| `docs/guide.md` and `architecture.md` stay | links from `AGENTS.md`, skills |
| `src/incident_agent/` stays | `pytest.ini` `pythonpath`, `mypy.ini`, `run.py`, `ruff.toml` |

Hooks, CI workflows, `release.yml` and the board scripts read paths too: each one is grepped and fixed in task 2.

## Breaking-contract proposal (owner decides first)

- File paths of `docs/` change; links from outside the repo (the published Pi URL `.../downloads/oncall-agent/`) stay identical because `publish_pi.sh` flattens `docs/site/` to the same destination.
- Imports (`incident_agent.*`) do not change: the extra `src/` level in the issue is read as "do not nest more", so we keep `src/incident_agent/` (standard Python layout). Renaming it would touch every import and gain nothing for an architect.
- Pre-1.0, so a breaking change bumps the minor: 0.36.0.

## Risks

- Old external links to `docs/*.md` on GitHub break: mitigated by moving only images, site files and 4 pages, and checking links.
- Parallel PRs (#66, #67, others) touch `docs/`: land this one when the queue is empty, rebase them after.
- `check_slides.py` and e2e tests hold paths: covered by AC-TD2.2 and AC-TD2.4.

## Tasks

- [x] Tests first: `tests/unit/test_repo_layout.py` (allowed list, indexes, paths exist, links)
- [x] Step 1: README as single entry by audience, with the map and architecture picture
- [x] Step 2: move site files to `docs/site/` and images to `docs/assets/`, fix every path
- [x] Step 3: folder README indexes, names by one job
- [x] Bump `VERSION` to 0.36.0, `CHANGELOG.md`
