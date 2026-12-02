---
type: PRD
title: PRD v0.9.0 A calmer, more immersive pitch and clearer release and CI notes
release: v0.9.0
spec: none (documentation and presentation)
status: shipped
backfilled: false
---
# PRD v0.9.0: A calmer, more immersive pitch and clearer release and CI notes

**Problem:** the slides are still overwhelming for a first-time viewer, use emojis, and have no sense of presence; release notes and CI summaries do not explain themselves.
**Goal:** a high-level pitch a stranger follows in two minutes, with icons and optional sound; every release note and CI run opens with a plain leading paragraph followed by a clearly separate list of changes.

## Scope

- Slides: fewer, lighter slides, one visual each, SVG icons instead of emojis, optional synthesized sound (off by default), tagline removed
- Release notes and CHANGELOG: leading paragraph, then a bullet list under "What changed"
- CI and nightly workflows: descriptive job and step names, and a run summary that opens with a leading paragraph and bullets
- Confirm the OKF check and the tracked GitHub issues from v0.8.0 stay in place

**Out of scope:** recorded or licensed audio files, a live model in the browser.

## Tasks

- [x] Slides: fewer, lighter slides, one visual each, SVG icons instead of emojis, optional synthesized sound (off by default), tagline removed
- [x] Release notes and CHANGELOG: leading paragraph, then a bullet list under "What changed"
- [x] CI and nightly workflows: descriptive job and step names, and a run summary that opens with a leading paragraph and bullets
- [x] Confirm the OKF check and the tracked GitHub issues from v0.8.0 stay in place

## Acceptance

Presentation and tooling release. Checks: OKF and PRD tests still pass; CI jobs lint, types, secrets, audit and test stay green; the nightly run summary shows the explanation first.

## Evidence

Filled at release.
