---
type: Spec
title: SPEC v0.15.0 Spec and PRD review gate
release: v0.15.0
version: 0.15.0
issue: 47
prd: PRD-v0.15.0.md
status: in review
---
# SPEC v0.15.0: Spec and PRD review gate

**Issue:** [#47](https://github.com/murilobellatini/oncall-agent/issues/47) | **Version:** 0.15.0 | **PRD:** [PRD-v0.15.0](PRD-v0.15.0.md)

This pair is the example of the new format: one PRD and one SPEC per issue and version, never one big file. The acceptance criteria use the line format `trace_report.py` reads: `**AC-id** text. *Test: `file`*`.

## Test strategy

- All tests are unit tests with fakes: the check takes the PR body, the changed files and the card status as arguments, so no network and no cost.
- One test file per script: `tests/unit/test_check_spec_pair.py`, `tests/unit/test_spec_migration.py`, `tests/unit/test_trace_report.py`, plus new cases in `tests/unit/test_check_go_gate.py`.
- Failure paths first: each rule of the check has a test that fails on purpose.
- The migration test counts criteria before and after the split (run once on the old file saved as a fixture).
- Moving a card and the `PRD` field are checked by hand at close (`gh` needs a token).

## Acceptance criteria

### R1 Layout and header
- **AC-R1.1** Given an issue and a version, when the specs are written, then `specs/releases/` holds `PRD-v<version>.md` and `SPEC-v<version>.md`, one pair per issue. *Test: `unit/test_check_spec_pair`*
- **AC-R1.2** Given a pair, when read, then both headers hold the same `issue` and `version`, and `prd` or `spec` names the other file. *Test: `unit/test_check_spec_pair`*

### R2 Migration of `specs/SPEC.md`
- **AC-R2.1** Given the old SPEC, when split, then every AC id appears exactly once in the new files, none lost or duplicated. *Test: `unit/test_spec_migration`*
- **AC-R2.2** Given the new `specs/SPEC.md`, when read, then it is an index of 40 lines or less that links every `SPEC-v*.md`. *Test: `unit/test_spec_migration`*
- **AC-R2.3** Given the per-release files, when the traceability report runs, then it reads all of them and each AC shows its test and result. *Test: `unit/test_trace_report`*

### R3 The CI check (`scripts/check_spec_pair.py`)
- **AC-R3.1** Given a PR that closes #n and lacks one of the two files in its diff, when checked, then it fails and names the missing file. *Test: `unit/test_check_spec_pair`*
- **AC-R3.2** Given a pair whose issue or version differs from the PR's issue or from each other, when checked, then it fails and shows both values. *Test: `unit/test_check_spec_pair`*
- **AC-R3.3** Given a pair that does not link each other, when checked, then it fails. *Test: `unit/test_check_spec_pair`*
- **AC-R3.4** Given a SPEC with an AC that names no test, when checked, then it fails and names the AC. *Test: `unit/test_check_spec_pair`*
- **AC-R3.5** Given a complete pair for #n, when checked, then it passes; on a ready PR the version also equals `VERSION`. *Test: `unit/test_check_spec_pair`*

### R4 Gates
- **AC-R4.1** Given a draft PR, when the build gate runs, then it is skipped; given a ready PR, the card must be in In Development. *Test: `unit/test_check_go_gate`*
- **AC-R4.2** Given a draft PR, when the gate 0 rule runs, then the card must be in Specification, Spec Review or In Development, else it fails. *Test: `unit/test_check_go_gate`*
- **AC-R4.3** Given the constitution, when read, then it says which gates CI enforces and which stay a written rule. *Test: `unit/test_repo_hygiene`*

### R6 Tasks and evidence per release
- **AC-R6.1** Given a release SPEC, when read, then it holds its own `## Tasks` checklist, so what was planned and done is traceable per release, not in one file. *Test: `unit/test_spec_migration`*
- **AC-R6.2** Given the traceability report, when it runs, then it shows tasks done of total per release next to the criteria. *Test: `unit/test_trace_report`*

### R7 Method note
- **AC-R7.1** Given `specs/README.md`, when read, then it says this repo uses a custom light spec-driven method and lists the trade-offs against spec kits, with sources. *Test: `unit/test_spec_migration`*

### R8 No empty folders
- **AC-R8.1** Given `specs/`, when listed, then no folder holds only a README, and the release notes do not link a `mocks` folder. *Test: `unit/test_spec_migration`*

### R5 Issue links
- **AC-R5.1** Given an issue with a spec PR, when checked, then its text links both files. *Test: `unit/test_check_spec_pair`*
- **AC-R5.2** Given the card, when the agent drafts the specs, then the `PRD` field holds the PRD file link. *Test: manual (checked at close)*

## Design

### (a) File layout, naming, header

```
specs/releases/PRD-v0.15.0.md      why and what, tasks, risks
specs/releases/SPEC-v0.15.0.md     acceptance criteria and test strategy
```

- Name: `PRD-v<X.Y.Z>.md` and `SPEC-v<X.Y.Z>.md`. The version is the one the PR will bump `VERSION` to.
- Front matter on both: `issue: 47`, `version: 0.15.0`, and `spec: SPEC-v0.15.0.md` (in the PRD) or `prd: PRD-v0.15.0.md` (in the SPEC).
- First body line of both: `**Issue:** [#47](...) | **Version:** 0.15.0 | **SPEC:** [...]`. The check reads the front matter; the line is for people.
- New `specs/TEMPLATE-SPEC.md` next to `specs/TEMPLATE-PRD.md`.

### (b) Migration of `specs/SPEC.md`

| New file | Takes | Why |
|---|---|---|
| `SPEC-v0.1.0.md` | S1, S2, S3, S4 (AC4.2 to AC4.4), S5, S7 | first agent |
| `SPEC-v0.2.0.md` | AC4.1, S6 | paging rule, tool contract (marked v0.2.0) |
| `SPEC-v0.4.0.md` | S8, S9 | agentic loop |
| `SPEC-v0.13.1.md` | T1 | tools page |
| `SPEC-v0.14.0.md` | D1 | answer deck |
| `SPEC-v0.14.1.md` | D4 | deck owner feedback |
| `specs/planned/SPEC-always-on-intake.md` | N1 to N4 and the N tasks | `Test: planned`, no issue yet; gets a version when scheduled |

- Ids do not change, so every link and test docstring keeps its meaning.
- `specs/SPEC.md` stays as a short index: goal, users, success, out of scope, the PDF traceability table, and one table `version | issue | PRD | SPEC`.
- Each release SPEC gets a `## Tasks` list: the old T1 to T7 go to `SPEC-v0.1.0.md` (ticked), the N tasks to the planned file (open). The PRD keeps its own tasks and its `## Evidence` says what was done.
- The mocks folder held only a README, so it is removed. A mock lives in the SPEC (section Mock) or in `docs/`; the `mock` skill and the release notes stop pointing at `specs/mocks`.
- Old pairs have no `issue` header until backfilled; the check only runs on the PR's own pair.
- Files that read `specs/SPEC.md` and change:
  - `scripts/trace_report.py` (reads the files from a glob of `specs/releases/SPEC-v*.md` and `specs/planned/`)
  - `scripts/make_playground.py` and `scripts/make_diagrams.py` (count ACs with `rglob("SPEC*.md")`)
  - `scripts/release_notes.py` (links `SPEC-<tag>.md` first, the index as fallback)
  - docstrings in `tests/scenarios/test_loop.py`, `tests/unit/test_tool_allowlist.py`, `tests/unit/test_contract.py`
  - text in `CONSTITUTION.md`, `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `GEMINI.md`, `.github/copilot-instructions.md`, `docs/sdd.md`, `docs/guide.md`, `docs/traceability.md`, `docs/README.md`, `docs/interview/industry-ai-fit.md`, `specs/README.md`, `specs/releases/README.md`, skills `spec`, `deliver`, `issue`, `board`
- The release workflow only reads the PRD, so it stays as is.

### (c) The CI check

`python scripts/check_spec_pair.py --text "<PR body>" --files "<changed files>" [--ready]`

- **Inputs:** the issue number from `Closes #n` (same regex as the build gate), the PR's changed files (`gh pr diff --name-only`), the `VERSION` file, and whether the PR is a draft.
- **Rules:**
  1. The PR closes exactly one issue.
  2. The diff adds or changes one `PRD-v*.md` and one `SPEC-v*.md` with the same version (an old pair cannot pass).
  3. Both headers say `issue: n` and `version`, equal to the filename.
  4. Each names the other file and that file exists.
  5. Every AC line in the SPEC names a test (a `planned` or `manual` test is allowed and visible).
  6. On a ready PR, `version` equals `VERSION`; on a draft this is skipped, the bump comes with the code.
- **Messages** (one line each, plain):
  - `specs: #47 has no SPEC-v*.md in this PR`
  - `specs: PRD says issue 47, SPEC says issue 46`
  - `specs: PRD-v0.15.0.md and SPEC-v0.14.0.md differ in version`
  - `specs: SPEC-v0.15.0.md does not link PRD-v0.15.0.md`
  - `specs: AC-R3.4 names no test`
- **CI:** a new job `specs` in `ci.yml`, same shape as `gate`. The workflow also runs on `ready_for_review` and `converted_to_draft` (not in the default types), and a pre-push step runs the same script.
- **Draft PRs:** the build gate skips them (`if: github.event.pull_request.draft == false`). The pair check runs on them (rules 1 to 5), so the owner reviews a consistent pair. Gate 0 runs on drafts: the card must be in Specification, Spec Review or In Development.

### (d) What GitHub enforces and what it does not

| Gate | Can CI enforce it? | Minimum we build | Stays a written rule |
|---|---|---|---|
| 0: only the owner moves a card into Specification | No. Project field changes carry no reliable actor in the API, and a user-owned project sends no workflow event for them (to verify). | A spec PR fails unless its card is in Specification, Spec Review or In Development | The agent never moves a card into Specification |
| 1: spec approved, then build | Partly | The build gate on ready PRs; the pair check | The agent never moves a card to In Development |
| 2: only the owner accepts | No. Closing an issue and moving a card are open to the agent's token. | `sync_board.py` closes only cards the owner put in Done | The agent never moves a card to Done and never closes an accepted issue |

- Red checks do not block a merge while `main` is unprotected (branch protection needs a paid plan or a public repo, issue [#9](https://github.com/murilobellatini/oncall-agent/issues/9)). Until then the rule is: the agent merges only green PRs of cards in In Development, and the owner merges the rest.
- A required review from the owner would be the best gate 1 and 2 signal; it needs branch protection too.
- The constitution gets one short table like this one (AC-R4.3).

### (e) How the issue links both files

- The issue text links the draft PR, the PRD and the SPEC inline, as `blob/<branch>/specs/releases/...` while the PR is open. The `close` skill rewrites them to `blob/main/` after the merge, because the branch is deleted.
- The `PRD` card field holds the PRD file link, set by the agent when it drafts the specs (the owner or the agent can set it).
- The agent moves the card to Spec Review when the draft PR is ready for review.

### (f) Method note: a custom light method

`specs/README.md` gets a short section "Method" (AC-R7.1). Short online research (2026 comparisons of [GitHub Spec Kit](https://github.com/github/spec-kit), [OpenSpec](https://github.com/Fission-AI/OpenSpec) and [Kiro](https://kiro.dev)) gives the trade-offs:

| | Spec Kit | OpenSpec | Kiro | This repo |
|---|---|---|---|---|
| Weight | heavy process, many steps | light, for existing code | IDE-bound workflow | lightest: two files per issue |
| Tools | 30+ agents | any agent | its own agent | any agent, via `AGENTS.md` |
| "Done" | tasks and checklists | loosely defined | EARS and property tests | every criterion names a test, CI checks it |
| Cost | long to learn | few guarantees | vendor lock-in | we maintain our own scripts |

- We give up the ready-made tooling and community of a kit; we gain gates tied to our board and a check in CI. Consensus of the sources: the tools fit different situations, none wins; a benchmark claim of better merge rates is one vendor test, so we do not use it.

### (g) Mock

Failing run (draft PR for #47 with a SPEC from the wrong version):

```
$ python scripts/check_spec_pair.py --text "Closes #47" --files "specs/releases/PRD-v0.15.0.md specs/releases/SPEC-v0.14.0.md"
specs: PRD-v0.15.0.md and SPEC-v0.14.0.md differ in version
specs: SPEC-v0.14.0.md says issue 21, the PR closes #47
specs: SPEC-v0.14.0.md does not link PRD-v0.15.0.md
specs: failed, 3 problems
```

Passing run:

```
$ python scripts/check_spec_pair.py --text "Closes #47" --files "specs/releases/PRD-v0.15.0.md specs/releases/SPEC-v0.15.0.md"
specs: ok, #47 has PRD-v0.15.0.md and SPEC-v0.15.0.md (19 criteria, all name a test)
```

`specs/releases/` after the migration:

```
specs/
  SPEC.md                      index: goal, PDF table, version | issue | PRD | SPEC
  TEMPLATE-PRD.md
  TEMPLATE-SPEC.md             new
  planned/
    SPEC-always-on-intake.md   N1 to N4, Test: planned
  releases/
    PRD-v0.1.0.md ... PRD-v0.14.0.md   unchanged
    SPEC-v0.1.0.md             S1 to S5, S7
    SPEC-v0.2.0.md             AC4.1, S6
    SPEC-v0.4.0.md             S8, S9
    SPEC-v0.13.1.md            T1
    SPEC-v0.14.0.md            D1
    PRD-v0.15.0.md             this pair
    SPEC-v0.15.0.md
```

## Open questions for the owner

1. **Split the old SPEC now or only from now on?** A: split now (clean, one rule, migration test guards it). B: keep `SPEC.md` and only add new files (smaller PR, two formats). Recommend A.
2. **Run the pair check on draft PRs?** A: yes, rules 1 to 5 on drafts, the version rule only when ready. B: only when ready (drafts stay free, errors come late). Recommend A.
3. **Where do the planned intake criteria go?** A: `specs/planned/` with `Test: planned`. B: stay in the index file (index grows). Recommend A.
4. **Gate 2: how far do we go?** A: written rule plus `sync_board.py` closes only Done cards. B: give the agent a token without permission to close or move to Done (not possible on a user-owned project, to verify). Recommend A.
5. **Old links to `specs/SPEC.md` in release notes and docs.** A: keep the index file as the stable link target. B: remove it and link per release. Recommend A.

## Tasks

- [ ] Tests first: `test_check_spec_pair`, `test_spec_migration`, `test_trace_report`, draft cases in `test_check_go_gate`
- [ ] `scripts/check_spec_pair.py` and its CI job `specs`
- [ ] Draft rule in `scripts/check_go_gate.py` and the `gate` job
- [ ] Split `specs/SPEC.md` into `SPEC-v*.md` files, per-release tasks, an index
- [ ] Method note, remove `specs/mocks`, update constitution, skills, docs
