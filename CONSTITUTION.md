---
type: Policy
title: Coding Constitution
description: Principles for every human and AI contribution, with the check that enforces each one.
---
# Coding Constitution

These rules apply to every human and AI contribution. Each rule lives here once, with its check; a rule without a check is only a wish.

## Code

- **Quality:** independently testable features, explicit and tested business logic, simple over abstract, strict types, methods under 70 lines.
- **Readable code:** at most 2 levels of nesting, early returns, one job per function, no repeated logic; extract a named method.
- **Docstrings everywhere:** every function, method and class says in plain words what it does.
- **Typed words and shapes:** fixed words are `StrEnum`s of `words.py`, known shapes are dataclasses.
- **Zero-cost tests:** everything runs locally with fakes, never a real LLM or paid API.
- **Security, proportionate:** validate server side at every boundary, least privilege, human approval for risk.
- **No secrets:** never in code, git or output. `.env` is git-ignored.
- **Safety in code:** guardrails live in `safety/`, never only in a prompt. The harness verifies outcomes; the model never grades itself.
- **Low token use:** small one-job files, no dead code.

## Docs

- **Evidence:** numbers, not adjectives.
- **Short writing:** everything written follows the skill `write-short`.
- **Digestible slides:** one idea per slide, inside a word, card, link and image budget.
- **Decisions as ADRs:** every decision is an ADR in `docs/adr/`; the skill `decide` writes it.
- **Links checked:** `scripts/checks/check_links.py`.
- **Spec first:** one PRD and one SPEC per issue, same issue and version, reviewed in a draft PR first. Every criterion names its test.

## Work flow

- **Backlog first:** every ask becomes an issue on the board with its own PRD. `Priority` ranks the work; `Waiting on` says why a card is stuck.
- **Columns and gates:** Backlog, Specification, Spec Review, In Development, Acceptance, Done.
- **The owner's gates:** only the owner moves a card into Specification, In Development (gate 1: spec approved, the only build trigger) and Done (gate 2: accepted). Before gate 1, agents write only specs, in a draft PR; a ready PR for another card is not merged.
- **Agent moves:** Specification to Spec Review when the draft is ready; In Development to Acceptance after the merge (`scripts/board/sync_board.py`).
- **Small isolated PRs:** one concern per PR, in its own worktree.
- **Pre-push only:** tests and checks run only in the pre-push hook. Never run `scripts/dev.sh test` or `check` by hand before pushing; commit often, push once, fix and push again only if it fails.
- **Merge queue:** an agent is done at a green, queued PR. The queue squash-merges one PR at a time, never red; a conflict is labelled `needs-fix`.
- **Close only via Acceptance:** an agent never closes, drops or merges an issue outright: the card moves to Acceptance, the owner moves it to Done. Every close has a reason comment. The agent ticks `Check before closing` items with proof; open ones end `(owner)` with a link.
- **Pushback:** Acceptance back to In Development, with remarks.
- **Sub-agents by default:** the main chat plans and never builds; every build, spec and fix goes to a sub-agent on the card's `Build model` (`Spec model` for a spec); Opus gets 3 loops, then hands its plan to a smaller model.
- **Clean up after merge:** delete the branch and remove the worktree.

## Enforcement map

| Rule | Check |
|---|---|
| Methods under 70 lines, files about 300 lines | `tests/unit/test_repo_hygiene.py` |
| No secrets in code or git | `tests/unit/test_repo_hygiene.py`, `.gitignore` for `.env` |
| Zero-cost tests | tests use `ScriptedLLM` and a mocked HTTP client only |
| Safe autonomy | `safety/guardrails.py`, `tests/scenarios/` |
| Merge queue | `tests/unit/test_merge_queue.py` |
| Spec first | `scripts/checks/check_spec_pair.py`, CI job `specs`, `tests/unit/test_check_spec_pair.py` |
| Backlog first | project board columns, PR template asks the issue number |
| Gates 0 and 1 | `scripts/checks/gates.py go`, CI job `gate`, pre-push |
| Open items owned | `scripts/checks/gates.py open`, CI `ci.yml` |
| Gate 2, close only via Acceptance | `scripts/checks/gates.py close`, `sync_board.py`, `tests/unit/test_close_gate.py`; Written rule: mover unknowable |
| No old board names | `scripts/checks/check_code.py legacy`, `tests/unit/test_check_legacy_names.py`, CI lint and pre-push |
| Decisions as ADRs | `tests/unit/test_adr.py` |
| Readable code | `scripts/checks/check_code.py nesting`, `tests/unit/test_check_nesting.py`, CI and pre-push |
| Docstrings everywhere | `scripts/checks/check_code.py docstrings`, `tests/unit/test_check_docstrings.py`, CI and pre-push |
| Typed words and shapes | `scripts/checks/check_typed_shapes.py`, CI and pre-push |
| Clean up after merge | `scripts/hooks/post-merge`; GitHub deletes remote branches |
| Versioned releases | `VERSION`, `CHANGELOG.md`; CI tags and releases, `scripts/ci/releases.py check` in CI and pre-push |
| Digestible slides | `scripts/deck/check_slides.py`, `tests/unit/test_slides_digestible.py` |
| Readable history | `scripts/checks/check_commit_msg.py` in the commit-msg hook and in CI |
| Model fit | `.claude/skills/pick-model`, `scripts/board/set_models.py`, `tests/unit/test_model_fit.py` |
| Branching | `scripts/hooks/pre-push` (branch names, no direct push to main) |

## Branching, commits, versions

Trunk-based: `main` is always releasable. Every change reaches `main` through a green-CI pull request, squashed into one commit.

- **Branches:** `feat/`, `fix/`, `docs/`, `ci/`, `chore/`, `refactor/` or `test/`, then a lowercase dashed topic.
- **Commits and PR titles:** `type(scope): plain words`, at most 60 characters, no full stop. Types: feat, fix, docs, ci, chore, refactor, test, perf.
- **Versions (SemVer):** `feat` is minor, `fix` is patch, breaking is major and proposed first. CI tags each `CHANGELOG` version; never tag by hand.
