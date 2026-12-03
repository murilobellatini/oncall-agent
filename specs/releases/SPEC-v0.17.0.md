---
type: Spec
title: SPEC v0.17.0 Decisions as ADRs
release: v0.17.0
version: 0.17.0
issue: 54
prd: PRD-v0.17.0.md
status: approved
---
# SPEC v0.17.0: Decisions as ADRs

**Issue:** [#54](https://github.com/murilobellatini/oncall-agent/issues/54) | **Version:** 0.17.0 | **PRD:** [PRD-v0.17.0](PRD-v0.17.0.md)

One decision, one short file. The acceptance criteria use the line format `trace_report.py` reads.

## Test strategy

- One test file, `tests/unit/test_adr.py`, no network, no cost. It reads `docs/adr/` and the repo files.
- Failure paths first: a fixture ADR missing a section, two files with one number, a bad file name. Each fails on purpose.
- Migration is checked against a small list of the ten numbered decision titles kept in the test.
- The owner reads one ADR at acceptance (manual).

## Acceptance criteria

### A1 Format
- **AC-A1.1** Given `docs/adr/`, when listed, then every ADR is named `NNNN-title.md` (four digits, lowercase words with dashes). *Test: `unit/test_adr`*
- **AC-A1.2** Given an ADR, when read, then it has the headings Status, Context, Decision and Consequences, and is 30 lines or less. *Test: `unit/test_adr`*
- **AC-A1.3** Given an ADR, when read, then Status is one of Proposed, Accepted, Superseded by NNNN. *Test: `unit/test_adr`*
- **AC-A1.4** Given the folder, when read, then numbers are unique and have no gaps. *Test: `unit/test_adr`*

### A2 Migration
- **AC-A2.1** Given the ten numbered decisions of the old `docs/decisions.md`, when migrated, then each has an ADR with its rejected option, reason and cost. *Test: `unit/test_adr`*
- **AC-A2.2** Given the Gemini Flash and build-or-buy decisions, when migrated, then ADR 0011 and 0012 exist. *Test: `unit/test_adr`*
- **AC-A2.3** Given the migration, when the repo is searched, then `docs/decisions.md` is gone and no file links to it. *Test: `unit/test_adr`*
- **AC-A2.4** Given `docs/adr/README.md`, when read, then it lists every ADR with number, title and status, and holds the assumptions and out-of-scope notes. *Test: `unit/test_adr`*

### A3 Links
- **AC-A3.1** Given `README.md` and `docs/README.md`, when read, then each links `docs/adr/README.md`. *Test: `unit/test_adr`*
- **AC-A3.2** Given `docs/site/deck.html`, when read, then its decision chips link `docs/adr/` and none links `decisions.md`. *Test: `unit/test_adr`*
- **AC-A3.3** Given the deck, when the slide check runs, then every slide stays inside its budget. *Test: `unit/test_slides_digestible`*

### A4 Skill and constitution
- **AC-A4.1** Given the skill `decide`, when read, then step Record and Output tell it to write `docs/adr/NNNN-title.md` and name no `decisions.md`. *Test: `unit/test_adr`*
- **AC-A4.2** Given `CONSTITUTION.md`, when read, then one sentence says every decision is an ADR and the enforcement map names `tests/unit/test_adr.py`. *Test: `unit/test_adr`*
- **AC-A4.3** Given `CONSTITUTION.md`, when counted, then it has 900 words or less. *Test: `unit/test_repo_hygiene`*

### A5 The check
- **AC-A5.1** Given an ADR without a required heading, when checked, then the test fails and names the file and heading. *Test: `unit/test_adr`*
- **AC-A5.2** Given two ADRs with one number, when checked, then the test fails and names both files. *Test: `unit/test_adr`*

## Design

### (a) The ADR format

Short on purpose, in the owner's style (see `write-short`). Header lines, then four headings.

```
docs/adr/0006-rollback-before-restart.md

# 0006 Rollback before restart

**Status:** Accepted | **Date:** 2026-11-20 | **Issue:** none

## Context
A restart hides a memory leak. It looks fixed, then the leak returns.

## Decision
When a deploy is the likely cause, the agent rolls back first and restarts only if that does not help.
Rejected: restart first.

## Consequences
- Scenario `rollback_fails` shows the leak returning after a restart.
- Slower when a restart would have been enough.
```

- Name `NNNN-title.md`: next free four-digit number, lowercase words, dashes. Numbers are never reused.
- Rejected options go in Decision, one line, so the old "considered and rejected" idea stays.
- A changed decision is a new ADR; the old one gets `Superseded by 0013`. Old ADRs are never rewritten.
- Optional line `**Issue:**` links the card or PR where it was decided. A new file `docs/adr/TEMPLATE.md` holds the format (named without a number, ignored by the check).

### (b) `docs/decisions.md`

It is removed. `docs/adr/README.md` replaces it: a lead paragraph, a table (`number | title | status`), then the Assumptions and Out of scope lists moved as they are. One place, no stub to keep in sync. The "Would sub-agents help?" paragraph becomes a consequence line of ADR 0002.

### (c) Links

- `README.md`: add "Decisions" to the reviewer row of the audience table.
- `docs/README.md`: replace the `decisions.md` row with `adr/` and one line.
- Deck: the two `Decisions` chips (loop slide, tradeoffs slide) point to `blob/main/docs/adr/README.md`; the tradeoffs chip may also link `0006-rollback-before-restart.md`. No new slide, so the budget holds.
- Other mentions fixed: `docs/architecture.md`, `docs/guide.md`, `docs/interview/industry-ai-fit.md`.

### (d) The skill `decide`

Step 6 becomes: "Record. After the answer, write `docs/adr/NNNN-title.md` from `docs/adr/TEMPLATE.md` (status Accepted, rejected options in Decision, cost in Consequences) and add it to the index." Output becomes: the note (one page, in chat or `specs/decisions/NAME.md`), then the ADR. The note stays the "before" document; the ADR is the "after" record. `docs/skills.md` says the same in one line.

### (e) Constitution

New sentence in Docs, plus the map row `| Decisions as ADRs | tests/unit/test_adr.py |`. Room is made as described in the PRD (three condensed bullets, no rule removed). The final wording is checked by AC-A4.2 and AC-A4.3.

### (f) The light check, two options

- **Option A: a unit test only** (`tests/unit/test_adr.py`). It runs in the normal pytest, so CI and pre-push already cover it. No new script, workflow or hook. Messages come from the assert text.
- **Option B: a script `scripts/check_adr.py`** with CI job and pre-push step, like `check_spec_pair`. A message per problem, usable in a PR comment, but a new script, test, job and docs.
- Rules in both: file name pattern, four headings, status value, 30 lines or less, unique and gapless numbers, index lists every file.
- Recommended: A. The checks are small and static; a script adds upkeep for no gain.

### (g) Mock of the check

Failing run:

```
$ .venv/bin/python -m pytest tests/unit/test_adr.py -q
FAILED test_adr_has_sections[0007-page-is-a-floor.md] - 0007-page-is-a-floor.md: missing heading "Consequences"
FAILED test_adr_numbers_unique - 0004-harness-verifies.md and 0004-outcome-from-metrics.md share number 0004
2 failed, 21 passed
```

Passing run:

```
$ .venv/bin/python -m pytest tests/unit/test_adr.py -q
24 passed
```

## Open questions for the owner

1. **Remove `docs/decisions.md` or keep it as an index?** A: remove, `docs/adr/README.md` is the index (one source). B: keep a stub that links the ADRs (old links survive, one more file). Recommend A.
2. **Where do assumptions and out of scope go?** A: into `docs/adr/README.md` under the table. B: a new `docs/assumptions.md`. Recommend A (no new file for seven lines).
3. **Check as a unit test or a script?** A: unit test only. B: `scripts/check_adr.py` with CI job. Recommend A.
4. **Add ADRs 0011 and 0012 beyond the ten?** A: yes, they are real decisions found in the playbook and the market benchmark. B: ten only, keep the issue narrow. Recommend A.
5. **Date and status on migrated ADRs.** A: Accepted, with the date of the first commit of that choice (from git log). B: Accepted, date of the migration. Recommend A (true history, cheap to look up).

## Tasks

- [x] Tests first: `tests/unit/test_adr.py`
- [x] Write the 12 ADRs, the template and `docs/adr/README.md`
- [x] Remove `docs/decisions.md`; fix every link to it
- [x] Link the index from `README.md`, `docs/README.md` and the deck
- [x] Change skill `decide` and `docs/skills.md`
- [x] Condense `CONSTITUTION.md`, add the rule and its map row
- [x] Bump `VERSION`, `CHANGELOG.md`
