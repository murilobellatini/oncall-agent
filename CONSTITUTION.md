---
type: Policy
title: Coding Constitution
description: Principles for every human and AI contribution, with the check that enforces each one.
---
# Coding Constitution

These rules apply to all human and AI contributions in `src/`, `tests/`, `specs/` and `docs/`. Each rule names the check that enforces it, because a rule without a check is only a wish.

## Principles

- **Architecture and code quality:** independently testable features, explicit and tested business logic, simple over abstract, strict types and type hints, short docstrings, methods under 70 lines.
- **Testing at zero cost:** everything runs locally with fakes; never spend money in tests or hooks, mock paid APIs.
- **Security, proportionate:** validate on the server side of every boundary, least privilege, no secrets in code or git, a human approval switch for risky actions.
- **Low token use:** small one-job files (about 300 lines), descriptive names, no dead code, a short README index per folder, quiet tests.
- **Evidence over claims:** numbers in READMEs (test count, steps, tokens) instead of adjectives.
- **Sparse docs:** each section opens with one short paragraph; bullets only when needed.
- **Digestible slides:** every slide has one idea and stays inside a budget (words, cards, links, images), so a viewer takes it in at a glance.
- **Readable history:** every commit subject says in plain words what happened, in under 60 characters, so an architect or product owner gets it in 3 seconds.
- **Spec first:** no feature without a PRD, a spec with acceptance criteria and tasks; every criterion names its test.
- **Backlog first:** every request becomes a GitHub issue on the project board "On-call agent: work board". The board is the single source of truth for priority: columns Backlog, Blocked, Go, Review, Done; the `Order` field ranks the work (1 is first) and the owner changes it. Only cards in Go are specified and built; a card moves to Review only when its pull request (`Closes #n`) is merged, and to Done when the owner accepts it (checklist ticked, PR merged and linked in the issue). Each PR is small and isolated, one concern only. An issue groups its PRs, ideally exactly one PR per issue; extra PRs come only from owner pushbacks (follow-ups that link the same issue). Agents merge a green PR of a Go card automatically (squash), never on red. Pushback: the owner moves the card back to Go with remarks and the agent opens a follow-up PR that links the same issue.
- **Parallel in isolation:** each card in Go is built in its own git worktree (`git worktree add ~/worktrees/<topic> -b feat/<topic>`), usually by its own sub-agent, so work never mixes and the main checkout stays clean.
- **Everything is an issue:** anything the owner asks becomes an issue with its own PRD (one issue, one PRD, one release) before any work starts.
- **Clean up after merge:** once a pull request is merged, delete its branch (remote and local) and remove its worktree (`git worktree remove`, then `git worktree prune`). Nothing obsolete stays behind.
- **Short issues and PRs:** every issue, pull request and doc follows the skill `write-short`: one short paragraph, then bullets only if needed, as short as possible so anyone understands it.
- **Never wait:** the main agent stays free for the owner. Waiting on CI, merges, releases or any slow process is done by a background sub-agent with a self-contained brief (what to watch, what to do on green, what to report). The main agent reports in one line and moves on.
- **Sub-agents by default:** the main chat only talks to the owner and plans. Anything that waits (CI, merge, release) and any independent task (a card, a PR, an audit, a batch of issue edits) runs in a background sub-agent with a self-contained brief: goal, links, what to do on green, what to report in one line. Do it inline only when it takes seconds and depends on the previous step. A shell `sleep` or `--watch` in the main chat is not a sub-agent.
- **Board transparency:** the board shows everything being collected (issue, requirements, PRD link, Priority, Package, Waiting on), so the owner sees it all and alone decides what is built next.
- **Go is the owner's gate:** nothing is built until the owner moves its card to Go, by hand. Agents never move a card to Go. Before that they may create issues, write PRDs, specs, mocks and decision notes, and collect requirements in the issue. Coding, tests, scripts, hooks and any change that is not documentation wait for Go. A pull request that closes a card not in Go is not merged.
- **Statuses in sync:** agents move a card to Review when its pull request is merged and close the issue once the owner moved it to Done; the owner alone moves cards to Go and Done. `scripts/sync_board.py` does the moves and runs at session start, after merges and on `git pull`.
- **Docstrings everywhere:** every function, method and class has a docstring that says in plain words what it does, so anyone can understand it without reading the body.

## Enforcement map

| Rule | Check |
|---|---|
| Methods under 70 lines, files about 300 lines | `tests/unit/test_repo_hygiene.py` |
| No secrets in code or git | `tests/unit/test_repo_hygiene.py`, `.gitignore` for `.env` |
| Zero-cost tests | tests use `ScriptedLLM` and a mocked HTTP client only |
| Safe autonomy | `safety/guardrails.py`, `tests/scenarios/` |
| Spec first | every AC in `specs/SPEC.md` names a test; `AGENTS.md` makes agents follow it |
| Backlog first | project board columns and `Order`, PR template asks for the issue number |
| Go is the owner's gate | `AGENTS.md`, skills `board`, `issue`, `deliver`, `close`; a CI check that the card is in Go before merge (planned in the issue, built after Go) |
| Docstrings everywhere | ruff docstring rules in CI (planned in the issue, built after Go) |
| Clean up after merge | GitHub deletes the remote branch on merge; `scripts/hooks/post-merge` runs `scripts/clean_branches.sh` on `git pull` in main |
| Versioned releases | `VERSION`, `CHANGELOG.md`, git tag; the release workflow builds the GitHub release from the tag |
| Digestible slides | `scripts/check_slides.py`, `tests/unit/test_slides_digestible.py` |
| Readable history | `scripts/check_commit_msg.py` in the commit-msg hook and in CI |
| Branching | `scripts/hooks/pre-push` (branch names, no direct push to main) |

## Branching and versions

The repository is trunk-based: `main` is always releasable, work happens on short-lived branches, and releases are tags. Every change reaches `main` through a pull request with green CI and is squashed into one readable commit.

- **Branches:** `feat/<topic>` for features, `fix/<topic>` for fixes, and `docs/`, `ci/`, `chore/`, `refactor/`, `test/` for the rest. Lowercase words with dashes.
- **Versions (SemVer):** a `feat` is a minor bump, a `fix` is a patch bump, a breaking change is a major bump and is proposed first. Pre-1.0, breaking changes bump the minor.
- **Tags:** after merging, tag `vX.Y.Z` on `main`. The release workflow checks `VERSION`, runs the tests and publishes the GitHub release with its notes.
- **Hotfix:** a `fix/` branch from `main`, a patch tag. No long-lived release branches.

## Commit messages

One line, `type(scope): plain words`, at most 60 characters, no full stop. Types: feat, fix, docs, ci, chore, refactor, test, perf. The squash commit takes the pull request title, so the history reads like a changelog.

Good: `feat(slides): two-step landing page`. Bad: `feat: PRD per release, quality and security gates, OKF check, narrated playground (v0.8.0)`.
