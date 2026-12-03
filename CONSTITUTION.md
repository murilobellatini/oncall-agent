---
type: Policy
title: Coding Constitution
description: Principles for every human and AI contribution, with the check that enforces each one.
---
# Coding Constitution

These rules apply to all human and AI contributions in `src/`, `tests/`, `specs/` and `docs/`. Each rule lives here once and names its check, because a rule without a check is only a wish. Skills hold the steps.

## Code

- **Quality:** independently testable features, explicit and tested business logic, simple over abstract, strict types, methods under 70 lines.
- **Docstrings everywhere:** every function, method and class says in plain words what it does.
- **Zero-cost tests:** everything runs locally with fakes, never the real LLM or a paid API.
- **Security, proportionate:** validate server side at every boundary, least privilege, human approval for risky actions.
- **No secrets:** never in code, git or output. `.env` is git-ignored.
- **Safety in code:** guardrails live in `safety/`, never only in a prompt. The harness verifies outcomes; the model never grades itself.
- **Low token use:** small one-job files (about 300 lines), no dead code.

## Docs

- **Evidence over claims:** numbers instead of adjectives.
- **Short writing:** every issue, pull request, doc and reply follows the skill `write-short`: one short paragraph, bullets only if needed. One idea per bullet.
- **Digestible slides:** one idea per slide, inside a budget of words, cards, links and images.
- **Links checked:** run `scripts/check_links.py` before posting a link.
- **Spec first:** one PRD and one SPEC per issue, same issue and version, reviewed in a draft PR before the build. Every criterion names its test.

## Work flow

- **Backlog first:** every ask becomes an issue on the board "OnCall Agent Delivery Tracker", with its own PRD. `Priority` ranks the work; `Waiting on` says why a card is stuck.
- **Columns and gates:** Backlog, Specification, Spec Review, In Development, Acceptance, Done. The owner acts in Backlog, Spec Review, Acceptance; the agent in Specification, In Development.
- **The owner's gates:** only the owner moves a card into Specification (gate 0: requirements correct, start), In Development (gate 1: spec approved, the only build trigger) and Done (gate 2: accepted). Before gate 1, agents write only specs and notes, in a draft PR. A ready PR for a card not in In Development is not merged.
- **Agent moves:** Specification to Spec Review when the draft is ready; In Development to Acceptance after the merge.
- **Board transparency:** the board shows requirements, PRD link, Priority, Package and Waiting on.
- **Small isolated PRs:** one concern per PR, built in its own worktree. An issue has ideally one PR.
- **Auto-merge on green:** agents squash-merge a green PR of an In Development card, never on red.
- **Pushback:** the owner moves the card from Acceptance back to In Development with remarks; the agent opens a follow-up PR.
- **Statuses in sync:** `scripts/sync_board.py` does the agent moves and closes Done issues, at session start and after merges.
- **Sub-agents by default:** the main chat talks to the owner and plans. Waiting (CI, merge, release) and independent tasks go to a background sub-agent with a self-contained brief and a one-line report.
- **Clean up after merge:** delete the branch (remote and local), remove the worktree, run `git worktree prune`.

## Enforcement map

| Rule | Check |
|---|---|
| Methods under 70 lines, files about 300 lines | `tests/unit/test_repo_hygiene.py` |
| No secrets in code or git | `tests/unit/test_repo_hygiene.py`, `.gitignore` for `.env` |
| Zero-cost tests | tests use `ScriptedLLM` and a mocked HTTP client only |
| Safe autonomy | `safety/guardrails.py`, `tests/scenarios/` |
| Spec first | `scripts/check_spec_pair.py`, CI job `specs`, `tests/unit/test_check_spec_pair.py` |
| Backlog first | project board columns and `Order`, PR template asks for the issue number |
| Gates 0 and 1 | `scripts/check_go_gate.py` (draft PR: Specification, Spec Review or In Development; ready PR: In Development), CI job `gate`, pre-push |
| Gate 2, who moves cards | Written rule: GitHub cannot tell who moved a card, and a red check blocks no merge while `main` is unprotected (issue #9). `sync_board.py` closes only Done cards |
| No old board names | `scripts/check_legacy_names.py`, `tests/unit/test_check_legacy_names.py`, CI lint and pre-push |
| Docstrings everywhere | `scripts/check_docstrings.py`, `tests/unit/test_check_docstrings.py`, CI and pre-push |
| Clean up after merge | GitHub deletes the remote branch on merge; `scripts/hooks/post-merge` runs `scripts/clean_branches.sh` on `git pull` in main |
| Versioned releases | `VERSION`, `CHANGELOG.md`, git tag; the release workflow builds the GitHub release from the tag |
| Digestible slides | `scripts/check_slides.py`, `tests/unit/test_slides_digestible.py` |
| Readable history | `scripts/check_commit_msg.py` in the commit-msg hook and in CI |
| Branching | `scripts/hooks/pre-push` (branch names, no direct push to main) |

## Branching, commits, versions

Trunk-based: `main` is always releasable. Every change reaches `main` through a pull request with green CI, squashed into one commit.

- **Branches:** `feat/<topic>`, `fix/<topic>`, and `docs/`, `ci/`, `chore/`, `refactor/`, `test/`. Lowercase words with dashes.
- **Commits and PR titles:** `type(scope): plain words`, at most 60 characters, no full stop. Types: feat, fix, docs, ci, chore, refactor, test, perf. The squash commit takes the PR title.
- **Versions (SemVer):** `feat` is minor, `fix` is patch, breaking is major and proposed first. Pre-1.0, breaking bumps the minor.
- **Tags:** after merging, tag `vX.Y.Z` on `main`. The release workflow checks `VERSION`, runs the tests and publishes the release.
- **Hotfix:** a `fix/` branch from `main`, a patch tag.
