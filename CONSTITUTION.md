---
type: Policy
title: Coding Constitution
description: Principles for every human and AI contribution, with the check that enforces each one.
---
# Coding Constitution

These rules apply to all human and AI contributions in `src/`, `tests/`, `specs/` and `docs/`. Each rule lives here once, with its check; a rule without a check is only a wish. Skills hold the steps.

## Code

- **Quality:** independently testable features, explicit and tested business logic, simple over abstract, strict types, methods under 70 lines.
- **Readable code:** at most 2 levels of nesting, early returns, one job per function, no repeated logic; extract a named method.
- **Docstrings everywhere:** every function, method and class says in plain words what it does.
- **Zero-cost tests:** everything runs locally with fakes, never the real LLM or a paid API.
- **Security, proportionate:** validate server side at every boundary, least privilege, human approval for risky actions.
- **No secrets:** never in code, git or output. `.env` is git-ignored.
- **Safety in code:** guardrails live in `safety/`, never only in a prompt. The harness verifies outcomes; the model never grades itself.
- **Low token use:** small one-job files (about 300 lines), no dead code.

## Docs

- **Evidence:** numbers, not adjectives.
- **Short writing:** everything written follows the skill `write-short`.
- **Digestible slides:** one idea per slide, inside a budget of words, cards, links and images.
- **Decisions as ADRs:** every decision is an ADR in `docs/adr/`; the skill `decide` writes it.
- **Links checked:** run `scripts/check_links.py` before posting a link.
- **Spec first:** one PRD and one SPEC per issue, same issue and version, reviewed in a draft PR before the build. Every criterion names its test.

## Work flow

- **Backlog first:** every ask becomes an issue on the board "OnCall Agent Delivery Tracker" with its own PRD. `Priority` ranks the work; `Waiting on` says why a card is stuck.
- **Columns and gates:** Backlog, Specification, Spec Review, In Development, Acceptance, Done. The owner acts in Backlog, Spec Review, Acceptance; the agent in Specification, In Development.
- **The owner's gates:** only the owner moves a card into Specification, In Development (gate 1: spec approved, the only build trigger) and Done (gate 2: accepted). Before gate 1, agents write only specs, in a draft PR. A ready PR for a card not in In Development is not merged.
- **Agent moves:** Specification to Spec Review when the draft is ready; In Development to Acceptance after the merge (`scripts/sync_board.py`).
- **Small isolated PRs:** one concern per PR, built in its own worktree.
- **Merge queue:** an agent is done at a green, queued PR; it may wait but need not. The queue squash-merges one PR at a time, never red; a conflict is labelled `needs-fix`.
- **Close only via Acceptance:** an agent never closes, drops or merges an issue outright: the card moves to Acceptance, the owner moves it to Done. Every close has a reason comment. The agent ticks verified `Check before closing` items with proof; open ones end `(owner)` with a link.
- **Pushback:** the owner moves the card from Acceptance back to In Development with remarks.
- **Sub-agents by default:** the main chat plans; waiting and independent tasks go to a sub-agent.
- **Clean up after merge:** delete the branch and remove the worktree.

## Enforcement map

| Rule | Check |
|---|---|
| Methods under 70 lines, files about 300 lines | `tests/unit/test_repo_hygiene.py` |
| No secrets in code or git | `tests/unit/test_repo_hygiene.py`, `.gitignore` for `.env` |
| Zero-cost tests | tests use `ScriptedLLM` and a mocked HTTP client only |
| Safe autonomy | `safety/guardrails.py`, `tests/scenarios/` |
| Merge queue | `tests/unit/test_merge_queue.py` |
| Spec first | `scripts/check_spec_pair.py`, CI job `specs`, `tests/unit/test_check_spec_pair.py` |
| Backlog first | project board columns and `Order`, PR template asks for the issue number |
| Gates 0 and 1 | `scripts/check_go_gate.py` (draft PR: before In Development; ready PR: In Development), CI job `gate`, pre-push |
| Open items owned | `scripts/check_open_items.py`, CI `open-items.yml` |
| Gate 2, close only via Acceptance | `scripts/check_close_gate.py`, `sync_board.py`, `tests/unit/test_close_gate.py`; Written rule: mover unknowable (#9) |
| No old board names | `scripts/check_legacy_names.py`, `tests/unit/test_check_legacy_names.py`, CI lint and pre-push |
| Decisions as ADRs | `tests/unit/test_adr.py` |
| Readable code | `scripts/check_nesting.py`, `tests/unit/test_check_nesting.py`, CI and pre-push |
| Docstrings everywhere | `scripts/check_docstrings.py`, `tests/unit/test_check_docstrings.py`, CI and pre-push |
| Clean up after merge | `scripts/hooks/post-merge`; GitHub deletes remote branches |
| Versioned releases | `VERSION`, `CHANGELOG.md`; `tag.yml` tags and releases, `scripts/check_releases.py` in CI and pre-push |
| Digestible slides | `scripts/check_slides.py`, `tests/unit/test_slides_digestible.py` |
| Readable history | `scripts/check_commit_msg.py` in the commit-msg hook and in CI |
| Branching | `scripts/hooks/pre-push` (branch names, no direct push to main) |

## Branching, commits, versions

Trunk-based: `main` is always releasable. Every change reaches `main` through a green-CI pull request, squashed into one commit.

- **Branches:** `feat/<topic>`, `fix/<topic>`, and `docs/`, `ci/`, `chore/`, `refactor/`, `test/`. Lowercase, dashes.
- **Commits and PR titles:** `type(scope): plain words`, at most 60 characters, no full stop. Types: feat, fix, docs, ci, chore, refactor, test, perf. The squash commit takes the PR title.
- **Versions (SemVer):** `feat` is minor, `fix` is patch, breaking is major and proposed first. Pre-1.0, breaking bumps minor.
- **Tags:** automatic. On `main`, `tag.yml` tags and releases every `CHANGELOG` version lacking one. Never tag by hand.
- **Hotfix:** a `fix/` branch from `main`, a patch tag.
