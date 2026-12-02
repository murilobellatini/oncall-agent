---
type: Documentation
title: Guardrails and security
description: The quality and security gates around the code, from commit to runtime, and what still needs a paid GitHub plan.
---
![security](banners/security.svg)

The agent is protected at runtime by guardrails in code, and the code itself is protected by layered gates: a check when you commit, more when you push, the same in CI on every push, and a real run every night. Each layer catches what the one before it missed.

![defence](diagrams/defence.svg)

## Gates

| Gate | What it checks | Where it runs |
|---|---|---|
| Ruff | style, bugs and security rules (the Bandit set) | pre-commit, pre-push, CI `lint` |
| mypy strict | full type hints in `src/` | pre-push, CI `types` |
| gitleaks | secrets in the diff and in history | pre-commit, CI `secrets` |
| pip-audit | known vulnerabilities in dependencies | CI `audit` |
| Dependabot | weekly updates for pip and Actions | GitHub |
| Hygiene tests | methods under 70 lines, files about 300 lines, no key-like strings, a PRD for the current version | tests |
| OKF test | every markdown file has `type` and a title or description | tests |
| Isolation | no network and no real key in tests | `tests/conftest.py` |
| Traceability | each acceptance criterion maps to a passing test | CI summary |
| Nightly run | four scenarios against real Gemini, checked against expected outcomes | CI `nightly-run` |

Runtime guardrails (allowlist, rollback first, protected database, paging rule, budgets, harness verification) are described in [architecture.md](architecture.md) and enforced by `src/incident_agent/safety/`.

## Process controls

- `CODEOWNERS`, a pull request template that asks for epic, acceptance criteria and PRD, and `SECURITY.md` for reports.
- Open decisions live as GitHub issues with labels and milestones, so the spec-driven work is tracked in one place.

## Not yet, and why

Code scanning (CodeQL), secret-scanning push protection and branch protection on a private repo need a paid GitHub plan. They are tracked in the issue "Enable features that need a paid GitHub plan".
