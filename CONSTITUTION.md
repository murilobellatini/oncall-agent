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
- **Spec first:** no feature without an epic and acceptance criteria in `specs/`; every criterion names its test.

## Enforcement map

| Rule | Check |
|---|---|
| Methods under 70 lines, files about 300 lines | `tests/unit/test_repo_hygiene.py` |
| No secrets in code or git | `tests/unit/test_repo_hygiene.py`, `.gitignore` for `.env` |
| Zero-cost tests | tests use `ScriptedLLM` and a mocked HTTP client only |
| Safe autonomy | `safety/guardrails.py`, `tests/scenarios/` |
| Spec first | every AC in `specs/EPIC-*.md` names a test; `AGENTS.md` makes agents follow it |
| Versioned releases | `VERSION`, `CHANGELOG.md`, git tag |
