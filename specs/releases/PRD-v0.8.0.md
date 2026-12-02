---
type: PRD
title: PRD v0.8.0 One PRD per release, quality gates, OKF check, tracked decisions
release: v0.8.0
spec: none (process and tooling)
status: shipped
backfilled: false
---
# PRD v0.8.0: One PRD per release, quality gates, OKF check, tracked decisions

**Problem:** releases cannot be traced to a PRD, security and quality scans are thinner than in the owner's production apps, markdown files are not checked against the Open Knowledge Format, and the owner's open decisions are not tracked.
**Goal:** every release has a PRD; lint, type, secret and dependency scans run before push and in CI; every markdown file passes an OKF check; open decisions live as GitHub issues with a milestone.

## Scope

- PRD per release (backfilled for v0.1.0 to v0.7.0), template, hygiene test that the current version has a PRD, release notes link to it
- Ruff (with security rules), mypy, gitleaks, pip-audit, Dependabot, pre-commit and pre-push hooks, SECURITY.md, CODEOWNERS, PR template
- OKF front matter on all markdown files plus a test that enforces it
- Skills flow diagram, guardrails and security page
- GitHub labels, milestones and issues for the owner's open decisions

**Out of scope:** CodeQL (needs GitHub Advanced Security), branch protection (plan limit), making the repo public.

## Tasks

- [x] PRD per release (backfilled for v0.1.0 to v0.7.0), template, hygiene test that the current version has a PRD, release notes link to it
- [x] Ruff (with security rules), mypy, gitleaks, pip-audit, Dependabot, pre-commit and pre-push hooks, SECURITY.md, CODEOWNERS, PR template
- [x] OKF front matter on all markdown files plus a test that enforces it
- [x] Skills flow diagram, guardrails and security page
- [x] GitHub labels, milestones and issues for the owner's open decisions

## Acceptance

Documentation and tooling release. Checks: `tests/unit/test_repo_hygiene.py` (PRD for the current version), `tests/unit/test_okf.py`, CI jobs lint, types, secrets, audit all green.

## Evidence

Filled at release.
