---
type: PRD
title: PRD v0.10.0 Two-step landing page, digestible slides, trunk branching and readable history
release: v0.10.0
spec: none (presentation and process)
status: shipped
backfilled: false
---
# PRD v0.10.0: Two-step landing page, digestible slides, trunk branching and readable history

**Problem:** the first screen still shows too much at once, nothing stops slides from growing heavy again, work lands directly on main, and commit subjects are too long to read at a glance.
**Goal:** a mobile-first landing page in two steps (the agent's mode, then the server health it is healing); a script that fails the build when a slide gets too dense; trunk-based branching with semver tags; commit subjects a product owner reads in under 3 seconds; releases built by CI.

## Scope

- Landing page: step 1 shows a pulsing agent icon with its colored mode; step 2 shows the server health it is tweaking
- `scripts/check_slides.py` plus a test and a CI step: budgets for words, cards, links, images per slide
- Constitution: trunk-based branching, feature and fix branches, semver tags; enforced by hooks
- Commit format check (hook and CI) and a release workflow that publishes releases from tags
- Synthesized sci-fi sound for slide and mode changes
- GitHub: branch protection and Projects where the plan allows, Dependabot alerts on

**Out of scope:** rewriting old commit history (no force push), live model calls in the browser.

## Tasks

- [x] Landing page: step 1 shows a pulsing agent icon with its colored mode; step 2 shows the server health it is tweaking
- [x] `scripts/check_slides.py` plus a test and a CI step: budgets for words, cards, links, images per slide
- [x] Constitution: trunk-based branching, feature and fix branches, semver tags; enforced by hooks
- [x] Commit format check (hook and CI) and a release workflow that publishes releases from tags
- [x] Synthesized sci-fi sound for slide and mode changes
- [x] GitHub: branch protection and Projects where the plan allows, Dependabot alerts on

## Acceptance

Presentation and process release. Checks: `tests/unit/test_slides_digestible.py`, `tests/unit/test_commit_rules.py`, OKF and PRD hygiene tests, CI jobs green, release created by the release workflow.

## Evidence

Filled at release.
