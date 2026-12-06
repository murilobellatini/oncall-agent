---
type: Guide
title: Contributing
description: How to propose, specify, build and ship a change in this spec-driven, open-source-ready repo.
---
# Contributing

Contributions are welcome, from people and from AI coding tools. The path is short: an issue, a spec, a test, then code. The same rules apply to everyone, and `AGENTS.md` carries them for AI tools.

1. **Open an issue.** For a new incident case use the template `New incident case`.
2. **Spec first.** Draft the PRD from `specs/TEMPLATE-PRD.md`, write `specs/releases/SPEC-vX.Y.Z.md` (same issue and version) with acceptance criteria that each name a test, and list the tasks. Wait for the owner's approval of the mock and criteria.
3. **Set up:** `scripts/dev.sh setup --dev` and `scripts/hooks/install-hooks.sh`. Tests need no key and no network.
4. **Test first, then code:** `scripts/dev.sh test` and `scripts/dev.sh check`. Follow `CONSTITUTION.md` (small files, methods under 70 lines, no secrets).
5. **Open a pull request** with a Conventional Commit title. CI runs the tests and the traceability report.

By contributing you agree that your work is licensed under Apache-2.0, like the rest of the repo. Be kind and constructive in reviews.
