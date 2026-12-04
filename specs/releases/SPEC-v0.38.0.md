---
type: Spec
title: SPEC v0.38.0 Incident report journey
release: v0.38.0
version: 0.38.0
issue: 76
prd: PRD-v0.38.0.md
status: in review
---
# SPEC v0.38.0: Incident report journey

**Issue:** [#76](https://github.com/murilobellatini/oncall-agent/issues/76) | **Version:** 0.38.0 | **PRD:** [PRD-v0.38.0](PRD-v0.38.0.md)

Recommended model: Sonnet. Round 3 of the owner's remarks on #76.

## Test strategy

Unit tests on files, no network, no cost: `tests/unit/test_adr.py`.

## Acceptance criteria

### J1 Decision recorded
- **AC-J1.1** Given the ADR index, when read, then ADR 0014 and its landscape note exist and the ADR links the assignment source. *Test: `unit/test_adr`*

### J2 Mock hosted on the Pi
- **AC-J2.1** Given `docs/site/mocks/journey/`, when read, then it holds index, report and issue pages. *Test: `unit/test_adr`*
- **AC-J2.2** Given `scripts/publish_pi.sh`, when read, then it copies `docs/site/mocks`. *Test: `unit/test_adr`*

## Tasks

- [x] Test first: `tests/unit/test_adr.py`
- [x] ADR, mock files, publish script
- [ ] Rebuilt report and deck (later, after the owner's go)

## Mock

Open `docs/site/mocks/journey/index.html`; published under the deck URL at `mocks/journey/`.
