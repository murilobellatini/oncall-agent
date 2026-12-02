---
type: PRD
title: PRD v0.12.0 Leaner slides that sell solution, architecture and delivery
release: v0.12.0
spec: none (presentation)
status: shipped
backfilled: false
---
# PRD v0.12.0: Leaner slides that sell solution, architecture and delivery

**Problem:** the first screen waits too long in the "investigating" mode, the playground needs explaining, the page is one large file, and the story under-sells the three things a hiring panel cares about most: the solution, the architecture and the delivery process.
**Goal:** a leaner page where a tap skips ahead, the playground explains itself in three short steps, the markup is small because it reuses the generated diagrams, and the story is organised as Problem, Solution, Architecture, Delivery.

## Scope

- Tap the agent to skip to the next mode; repeated steps in one mode run quickly; the hero is silent
- Playground: three-step hint, incident tabs with a short subtitle, one state view, simple bars, no speed controls (a `?speed=` parameter for tests)
- Page split into `index.html` (markup), `slides.css`, `app.js`, `sound.js`, `icons.js`; link chips filled from one repo path
- New slides: Architecture (layers) and Delivery pipeline (branch to nightly), using generated diagrams
- Wide diagrams scroll sideways on a phone instead of shrinking

**Out of scope:** new product features.

## Tasks

- [x] Tap the agent to skip to the next mode; repeated steps in one mode run quickly; the hero is silent
- [x] Playground: three-step hint, incident tabs with a short subtitle, one state view, simple bars, no speed controls (a `?speed=` parameter for tests)
- [x] Page split into `index.html` (markup), `slides.css`, `app.js`, `sound.js`, `icons.js`; link chips filled from one repo path
- [x] New slides: Architecture (layers) and Delivery pipeline (branch to nightly), using generated diagrams
- [x] Wide diagrams scroll sideways on a phone instead of shrinking

## Acceptance

Presentation release. Checks: `tests/e2e/test_slides.py` (9 browser tests, including tap-to-skip and link targets), slide budget test, hygiene tests, CI jobs green.

## Evidence

Filled at release.
