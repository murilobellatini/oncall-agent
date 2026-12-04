---
type: Spec
title: SPEC v0.43.0 Add .env.example
release: v0.43.0
version: 0.43.0
issue: 90
prd: PRD-v0.43.0.md
status: draft
---
# SPEC v0.43.0: Add .env.example

**Issue:** [#90](https://github.com/murilobellatini/oncall-agent/issues/90) | **Version:** 0.43.0 | **PRD:** [PRD-v0.43.0](PRD-v0.43.0.md)

Recommended model: Sonnet (small file, one test).

## Test strategy

Unit tests on plain files, no network, no cost: `tests/unit/test_env_example.py`. The test scans `src/`, `run.py` and `scripts/` for `os.environ` and `os.getenv` names, minus a short allowlist of CI-only names (`GITHUB_*`, `GH_TOKEN`). Edge cases: a variable added in code but not in the file fails; a key-like value (for example `AIza...`) fails.

## Acceptance criteria

### E1 Env example matches the code
- **AC-E1.1** Given `.env.example`, when read, then it has `GEMINI_API_KEY=` empty and `GEMINI_MODEL`, each with a one-line comment. *Test: `unit/test_env_example::test_example_has_key_and_model_with_comments`*
- **AC-E1.2** Given the variables read in `src/`, `scripts/` and `run.py` (minus the CI-only allowlist), when compared, then each is named in `.env.example`, and the file names no unused one. *Test: `unit/test_env_example::test_example_names_exactly_the_used_variables`*
- **AC-E1.3** Given `.env.example`, when scanned, then no value looks like a real key (non-empty `*_KEY`, `*_TOKEN`, or a long random string). *Test: `unit/test_env_example::test_example_has_no_real_looking_value`*
- **AC-E1.4** Given `.gitignore`, `docs/run-it-yourself.md` and `scripts/dev.sh`, when read, then `.env` is ignored, `.env.example` is not, and the guide and `dev.sh` name `.env.example`. *Test: `unit/test_env_example::test_gitignore_guide_and_dev_name_the_example`*

## Tasks

- [x] Tests first
- [x] `.env.example`, guide and `scripts/dev.sh` pointers
- [x] `VERSION` 0.43.0, `CHANGELOG.md`, ACs name their tests
