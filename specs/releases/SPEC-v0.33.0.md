---
type: Spec
title: SPEC v0.33.0 Diagram of the ways of working
release: v0.33.0
version: 0.33.0
issue: 48
prd: PRD-v0.33.0.md
status: done
---
# SPEC v0.33.0: Diagram of the ways of working

**Issue:** [#48](https://github.com/murilobellatini/oncall-agent/issues/48) | **Version:** 0.33.0 | **PRD:** [PRD-v0.33.0](PRD-v0.33.0.md)

The criteria use the line format `trace_report.py` reads: `**AC-id** text. *Test: `file`*`.

## What the diagram shows

Six columns left to right, coloured from `board_names.py` (blue for your turn, orange for the agent's). Under each column, who acts and the checks that guard it.

| Column | Who acts | Moved in by | Checks shown |
|---|---|---|---|
| Backlog | You | You drop an idea | Issue template, board fields (real: skill `issue`) |
| Specification | Agent | You, gate 0: requirements correct | Link check, spec and PRD pair (both real since #47) |
| Spec Review | You | Agent, draft ready | Draft PR gate, no deep nesting (real since #53) |
| In Development | Agent | You, gate 1: spec approved | Build gate, tests, docstrings, legacy names, ruff, mypy, secret scan, dependency audit, PR title (all real, CI and pre-push) |
| Acceptance | You | Agent, after the merge | `sync_board.py` moves the card (real) |
| Done | none | You, gate 2: accepted | `sync_board.py` closes the issue (real) |

Also drawn: the send-back arrow Acceptance to In Development, and your three views (Backlog list, Board, Your turn = Spec Review and Acceptance). Real checks have a solid border, planned ones a dashed border and the word `planned`. #47 and #53 shipped before this build, so every check is real today; the planned style stays for the next one, and is tested with a made-up entry.

## Mock

Look to approve before it is built (the real one is an animated SVG in the shared style).

```
  WAYS OF WORKING   you decide at three gates, the agent does the rest
  ------------------------------------------------------------------------------------
  BLUE = your turn        ORANGE = agent's turn        [ ] = check      [..] = planned

  Backlog      Specification     Spec Review    In Development     Acceptance     Done
  [YOU]   -->  [AGENT]      -->  [YOU]     -->  [AGENT]        --> [YOU]     --> [ - ]
    ^  gate 0 -+                   ^ agent        ^ gate 1 ---+      ^ agent       ^ gate 2
    | you drop an idea               moves it       you approve        moves it      you accept
    |                                                                  |
    |                                            <-- send back --------+

  Checks      issue            link check        draft PR          Build gate      sync_board     sync_board
  per step    template         spec+PRD pair     [no deep          tests           moves card     closes issue
              board fields                        nesting]         docstrings
                                                                  legacy names
                                                                   ruff, mypy
                                                                   secrets, audit
                                                                   PR title

  Your views:  Backlog (list)   Board (columns)   Your turn (Spec Review, Acceptance)
```

## Generator design

- **One generator:** a function `ways_of_working()` in `scripts/make_diagrams.py`, next to the others; `main` writes `docs/assets/diagrams/ways-of-working.svg` and the dark copy in `docs/assets/diagrams/dark/`.
- **Names, DRY:** it imports `COLUMNS`, `OWNER_TURN`, `AGENT_TURN` and `COLUMN_STYLE` from `scripts/board_names.py`. Column titles, the turn colour and the gate wording come from there; no column name is typed in the diagram code.
- **Enforcements:** one list `ENFORCEMENTS` of `(column, label, ref, status)`; `ref` is the file, job or hook that proves it (for example `scripts/check_go_gate.py`, CI job `gate`), status is `real` or `planned`.
- **Style:** the helpers `svg`, `box`, `card`, `arrow`, `txt` and the palette (ACC, OK, WARN, MUTE) already used; the flow arrows use the `flow` dashed animation, the planned boxes use the `pulse` animation, both stop under `prefers-reduced-motion`. Width 1280, light and dark through the same media query.
- **Banner:** a `ways` entry in `scripts/banners.json` (title "Ways of working", subtitle "You decide, the agent delivers"), made by `scripts/make_banners.py`.
- **Budget:** at most 6 columns, 4 words per check label, 3 lines per column of checks; the In Development checks fold into 4 lines.

## Where it is linked

- `README.md`: the diagram under one short paragraph, link to `docs/sdd.md`.
- `docs/sdd.md`: banner and diagram after the lifecycle diagram, one short paragraph.
- The answer deck (`docs/site/deck.html`): the diagram on the slide that explains how the work is done, with the paragraph from the README.

## Test strategy

- Unit tests with fakes only, no network, no cost: `tests/unit/test_ways_diagram.py` runs the generator and reads the SVG, the names file, `.github/workflows/ci.yml` and `scripts/hooks/pre-push`.
- Failure paths first: a column name changed in the SVG, a real check whose file is missing, a planned check that already exists, a planned check whose script is missing.
- The look is checked by hand against the mock at close (screenshot at desktop and phone width).

## Acceptance criteria

### W1 Content and flow
- **AC-W1.1** Given the generator, when it runs, then the SVG holds the six columns in the order of `COLUMNS`, each with the turn colour from `OWNER_TURN` or `AGENT_TURN`. *Test: `unit/test_ways_diagram`*
- **AC-W1.2** Given the SVG, when read, then it shows gates 0, 1 and 2 on the arrows into Specification, In Development and Done, the agent's two moves, and the send-back arrow. *Test: `unit/test_ways_diagram`*
- **AC-W1.3** Given the SVG, when read, then it shows the three views Backlog, Board and Your turn. *Test: `unit/test_ways_diagram`*

### W2 Names, DRY
- **AC-W2.1** Given the SVG, when every column-like title is extracted, then each is in `COLUMNS` and none is an old name (legacy check passes on the SVG and the generator). *Test: `unit/test_ways_diagram`*
- **AC-W2.2** Given a changed name in `board_names.py`, when the generator runs, then the SVG shows the new name with no other edit. *Test: `unit/test_ways_diagram`*

### W3 Enforcements
- **AC-W3.1** Given an enforcement marked real, when checked, then its file exists and its job or hook name appears in `ci.yml`, `scripts/dev.sh` or `scripts/hooks/pre-push` (CI and hook checks only). *Test: `unit/test_ways_diagram`*
- **AC-W3.2** Given an enforcement marked planned (a made-up entry), when drawn, then the SVG shows it dashed with the word `planned`, and the check fails if its script already exists. *Test: `unit/test_ways_diagram`*
- **AC-W3.3** Given the check list, when read, then it covers the build gate, docstrings, link check, legacy names, the spec and PRD pair and no deep nesting. *Test: `unit/test_ways_diagram`*

### W4 Links and banner
- **AC-W4.1** Given the repo, when read, then `README.md`, `docs/sdd.md` and `docs/site/deck.html` reference `ways-of-working.svg`, and the file exists. *Test: `unit/test_ways_diagram`*
- **AC-W4.2** Given `scripts/banners.json`, when banners are made, then the `ways` banner exists in `docs/assets/banners/` with an icon, title and subtitle. *Test: `unit/test_ways_diagram`*

### W5 Look
- **AC-W5.1** Given the SVG, when read, then it is 1280 wide, has light and dark colours, animates the arrows and planned boxes, and stops the animation under reduced motion, like the other diagrams. *Test: `unit/test_ways_diagram`*
- **AC-W5.2** Given the finished diagram, when the owner looks at it next to the mock, then it matches and reads at a glance on desktop and phone. *Test: manual (checked at close)*

## Tasks

- [x] Tests first: `tests/unit/test_ways_diagram.py`
- [x] `ENFORCEMENTS` and `ways_of_working()` in `scripts/make_diagrams.py`, light and dark
- [x] `ways` banner, links from `README.md`, `docs/sdd.md` and the deck
- [x] Bump `VERSION`, `CHANGELOG.md`

## Open questions for the owner

1. **Where does the enforcement list live?** A: in `make_diagrams.py` (one place, small). B: in its own file `scripts/enforcements.py` that the constitution map can also read (more DRY, one more file). Recommend A now, B if #47 or #53 need it.
2. **How many checks per column?** A: all of them, folded to 4 lines in In Development. B: only the five named in the issue, the rest in docs. Recommend A: you see the whole safety net.
3. **Where in the deck?** A: on the existing "how it is built" slide. B: a seventh slide (breaks the six-slide budget). Recommend A.
4. **Planned checks style?** A: dashed border plus the word `planned`. B: grey fill only. Recommend A, it also works without colour.
5. **Show the agent's tools (gh, hooks) too?** A: no, only columns, gates and checks. B: add a small legend of scripts. Recommend A, one idea per picture.
