---
type: Spec
title: SPEC v0.19.0 No deep nesting in code
release: v0.19.0
version: 0.19.0
issue: 53
prd: PRD-v0.19.0.md
status: in review
---
# SPEC v0.19.0: No deep nesting in code

**Issue:** [#53](https://github.com/murilobellatini/oncall-agent/issues/53) | **Version:** 0.19.0 | **PRD:** [PRD-v0.19.0](PRD-v0.19.0.md)

## Definition

- **Depth** of a function: the most blocks stacked inside it. Blocks are `if`, `for`, `while`, `try`, `with`, `match`. The function body itself is level 0.
- `elif` and `else` stay at the level of their `if`. A nested function or class is measured on its own.
- **Limit:** 2. A function at depth 3 or more fails.
- Scope: every `.py` under `src`, `scripts`, `tests` and `run.py`.

## Enforcement design: two options

| | A: ruff rules | B: small script (recommended) |
|---|---|---|
| How | `PLR1702` (`max-nested-blocks = 2`) and `C901` | `scripts/check_nesting.py`, AST walk like `check_docstrings.py` |
| Fit | `PLR1702` is a preview rule, so it needs `preview = true` and may change. `C901` measures branches, not depth, so it misses the goal. | Measures exactly the definition above |
| Message | Generic: `Too many nested blocks (3 > 2)` | Ours: names the function, depth and the fix: `extract a named method` |
| Baseline | None; a one-off exception needs a `noqa` per line | A shrinking baseline list while the refactors land |
| Cost | Zero code, one config line, but preview flag affects other rules | About 50 lines and one test file; same pattern as the docstring check |
| Output today | 12 findings, duplicated lines for 3 functions | 9 offenders, one line each |

**Recommendation: B.** It is stable, it says what to do, it supports a baseline so the check can land before the refactors, and it follows a pattern the repo already has. A stays a fallback if the owner prefers zero code (question 1).

## Read-only scan of the current code

Run with the chosen definition on 229 functions (a scratch script, no repo change). `ruff --preview --select PLR1702` agrees on the same files.

- **9 offenders**, in 9 files. 8 are at depth 3, 1 at depth 4. `src/` has 2, `scripts/` 5, `run.py` 1, `tests/` 1.

| File | Function | Depth |
|---|---|---|
| `scripts/make_playground.py` | `parse` | 4 |
| `src/incident_agent/core/agent.py` | `run` | 3 |
| `src/incident_agent/llm/gemini.py` | `_post` | 3 |
| `scripts/trace_report.py` | `rows` | 3 |
| `scripts/sync_board.py` | `main` | 3 |
| `scripts/make_deck.py` | `parse_log` | 3 |
| `scripts/check_slides.py` | `violations` | 3 |
| `run.py` | `load_dotenv` | 3 |
| `tests/unit/test_repo_hygiene.py` | `test_methods_under_70_lines` | 3 |

`tests/unit/test_repo_hygiene.py` is owned by the spec process and kept byte-identical (see `ruff.toml`), so touching it is question 3.

### Plan: small PRs, one concern each

1. Check, tests, CI and pre-push, constitution rule, baseline of the 9 entries. Closes nothing yet; a `feat` PR, no version bump.
2. `refactor(core): flatten agent run`
3. `refactor(llm): flatten gemini post`
4. `refactor(scripts): flatten make_playground parse`
5. `refactor(scripts): flatten trace_report rows`
6. `refactor(scripts): flatten sync_board main`
7. `refactor(scripts): flatten make_deck parse_log`
8. `refactor(scripts): flatten check_slides violations`
9. `refactor(run): flatten load_dotenv`
10. Last: empty baseline, remove the baseline code path, bump `VERSION` to 0.19.0, `CHANGELOG.md`, the test file (question 3) if the owner agrees.

Each refactor PR removes its own baseline entry, so CI proves the function is fixed. All PRs say `Closes #53` only in the last one; the others say `Part of #53`. Every PR is for a card in In Development.

## Constitution wording and word budget

`CONSTITUTION.md` has 899 of 900 words. New text is about 31 words:

- Bullet under Code: `**Readable code:** at most 2 levels of nesting, early returns, one job per function, no repeated logic; extract a named method.` (22 words)
- Map row: `| Readable code | scripts/check_nesting.py, CI and pre-push |` (9 words)

Words freed, so the total stays at 900 or less:

- Replace the bullet **Sub-agents by default** with a shorter one: drop the sentence `A shell sleep or --watch is not a sub-agent.` and the list `goal, links, what to do on green,` (about 14 words).
- Condense **Pushback** to `the owner moves the card back to In Development with remarks; the agent opens a follow-up PR.` (6 words).
- Condense **Clean up after merge** to `delete the branch and the worktree, then run git worktree prune.` (about 6 words).
- Cut `(test count, steps, tokens)` from **Evidence over claims** (4 words).

Total freed about 30, so the new total is about 900. The PR counts the words with `wc -w` and says the number.

## Tasks

- [x] Tests first: `tests/unit/test_check_nesting.py`
- [x] `scripts/check_nesting.py`, CI step and pre-push line
- [x] Constitution rule, map row and the words freed to stay at 900 or less
- [x] Refactor of the offenders in one PR, so no baseline list is needed
- [x] Bump `VERSION` to 0.19.0, `CHANGELOG.md`, ACs name their tests

## Test strategy

- Unit tests with fakes: the check parses source strings, so no files, no network, no cost. One test file: `tests/unit/test_check_nesting.py`.
- Failure first: each case that must fail is written before the code.
- The baseline test reads the real baseline list and fails if an entry no longer breaks the rule (it must shrink) or if a new entry is added.
- The refactor PRs add no new tests; the existing 100+ tests prove behaviour is unchanged, and each PR runs `.venv/bin/python -m pytest -q`.
- CI and pre-push wiring is checked by reading the files in a test, as the docstring check does.

## Acceptance criteria

### L1 The rule
- **AC-L1.1** Given the constitution, when read, then the readable code rule is stated once with the 5 parts (2 levels, early returns, one job, no repeated logic, extract a named method) and a map row names the check. *Test: manual (checked in the PR)*
- **AC-L1.2** Given the constitution, when counted, then it has 900 words or less. *Test: manual (`wc -w CONSTITUTION.md`, checked in the PR)*

### L2 The check (`scripts/check_nesting.py`)
- **AC-L2.1** Given a function with `for` inside `if` inside `try`, when checked, then it fails and prints `file:line: name depth 3, limit 2, extract a named method`. *Test: `unit/test_check_nesting`*
- **AC-L2.2** Given a function at depth 2, when checked, then it passes. *Test: `unit/test_check_nesting`*
- **AC-L2.3** Given an `if / elif / else` chain, when checked, then the branches count as one level. *Test: `unit/test_check_nesting`*
- **AC-L2.4** Given a nested function, when checked, then it is measured on its own and does not add to the outer one. *Test: `unit/test_check_nesting`*
- **AC-L2.5** Given `try`, `with`, `while` and `match` blocks, when checked, then each counts as one level. *Test: `unit/test_check_nesting`*
- **AC-L2.6** Given a file that fails the rule, when the script runs on it, then the exit code is 1 and the last line says `nesting: failed, <n> over the limit`; on clean code it prints `nesting: ok, 0 over the limit` and exits 0. *Test: `unit/test_check_nesting`*

### L3 Wiring
- **AC-L3.1** Given `ci.yml` and `scripts/hooks/pre-push`, when read, then both run `scripts/check_nesting.py`, in the lint job and before the push. *Test: `unit/test_check_nesting`*

### L4 The refactor
- **AC-L4.1** Given the repo at release, when the check runs, then 0 functions are over the limit, with no exception list. *Test: `unit/test_check_nesting`*
- **AC-L4.2** Given the refactor, when the full test run is done, then all existing tests pass; one test (`test_methods_under_70_lines`) was flattened with the owner's approval and checks the same thing. *Test: `unit/test_repo_hygiene`* and the existing scenario tests

### L5 Docs
- **AC-L5.1** Given `AGENTS.md` and the skills, when read, then the rule is not repeated; they point to the constitution. *Test: manual (checked in the PR)*
- **AC-L5.2** Given the release, when closed, then `VERSION` is 0.19.0 and the changelog lists the check and the refactors. *Test: `unit/test_repo_hygiene`*

## Mock

Failing run:

```
$ python scripts/check_nesting.py
scripts/make_playground.py:33: parse depth 4, limit 2, extract a named method
src/incident_agent/core/agent.py:64: run depth 3, limit 2, extract a named method
nesting: failed, 2 over the limit
```

Passing run (after the last refactor):

```
$ python scripts/check_nesting.py
nesting: ok, 229 functions checked, 0 over the limit
```

Before and after, the shape of a fix (names are examples):

```python
# before: depth 3
def load_dotenv(path):
    if path.exists():
        for line in path.read_text().splitlines():
            if "=" in line:
                ...


# after: depth 1 and 1, early return, named helper
def load_dotenv(path):
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        _set_env_line(line)
```

## Open questions for the owner

1. **Ruff rules or our own script?** A: ruff `PLR1702` (zero code, but a preview rule and generic messages). B: `check_nesting.py` (stable, clear message, baseline). Recommend B.
2. **Limit at 2 or 3?** A: 2 as you asked, 9 offenders to fix. B: 3, 1 offender, weaker rule. Recommend A.
3. **The test file `tests/unit/test_repo_hygiene.py` (byte-identical today)?** A: refactor it in the last PR with your approval. B: exclude it from the check with a named exception. Recommend A.
4. **When does the check land?** A: first, with a shrinking baseline (new code is protected at once). B: last, after the 8 refactors (no baseline code). Recommend A.
5. **How do we make room in the constitution?** A: condense four sentences as listed, no rule lost. B: raise the cap above 900 words. Recommend A.
