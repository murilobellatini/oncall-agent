---
type: PRD
title: PRD v0.11.0 A short README, animated diagrams, simpler live replay and browser tests
release: v0.11.0
spec: none (presentation and quality)
status: shipped
backfilled: false
---
# PRD v0.11.0: A short README, animated diagrams, simpler live replay and browser tests

**Problem:** the README is a long document instead of an entry point, diagrams have a fixed dark background and do not move, the live replay shows too much text, scroll sound is loud, sound is off by default, and nothing exercises the slides in a real browser before a release.
**Goal:** a README a visitor reads in under a minute and that routes by audience; transparent animated diagrams that work on light and dark themes; a live replay that shows only a colored state, one short action and four simple bars; browser end-to-end tests that gate every release.

## Scope

- README as a short entry point in the style of well-known open-source projects; the detail moves to `docs/guide.md`
- Transparent diagrams with flowing arrows, adaptive to light and dark, plus an always-dark variant for the slides
- Live replay step 2: colored state on top, one short action line, simple metrics
- Sound on by default (audio starts at the first tap or key, a browser rule), quieter scroll tone, faster hero loop
- Honest wording of the market claim: autonomy is earned in tiers
- Playwright tests for the slides in CI, in the release workflow and in pre-push

**Out of scope:** Terraform or any cloud infrastructure, an agent that fixes failing pull requests (tracked as a decision issue).

## Tasks

- [x] README as a short entry point in the style of well-known open-source projects; the detail moves to `docs/guide.md`
- [x] Transparent diagrams with flowing arrows, adaptive to light and dark, plus an always-dark variant for the slides
- [x] Live replay step 2: colored state on top, one short action line, simple metrics
- [x] Sound on by default (audio starts at the first tap or key, a browser rule), quieter scroll tone, faster hero loop
- [x] Honest wording of the market claim: autonomy is earned in tiers
- [x] Playwright tests for the slides in CI, in the release workflow and in pre-push

## Acceptance

Presentation and quality release. Checks: `tests/e2e/test_slides.py` (7 browser tests), slide budget test, OKF and PRD hygiene tests, CI jobs green including the new `e2e` job.

## Evidence

Filled at release.
