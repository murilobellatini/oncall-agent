<div align="center">

<img src="docs/assets/banners/hero.svg" alt="24/7 On-Call AI Agent" width="760">

**[Slides ↗](https://muriloapps.dpdns.org/downloads/oncall-agent/ "Opens an external site")** ·
**[Playground ↗](https://muriloapps.dpdns.org/downloads/oncall-agent/#play "Opens an external site")** ·
**[Run it yourself](docs/run-it-yourself.md)** ·
**[Docs](docs/README.md)** ·
**[Releases](https://github.com/murilobellatini/oncall-agent/releases)** ·
**[Contribute](CONTRIBUTING.md)**

<img alt="License Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-5ab0ff">
<img alt="Python 3.12+" src="https://img.shields.io/badge/python-3.12%2B-4cd08a">
<img alt="Spec-driven" src="https://img.shields.io/badge/process-spec--driven-b392f0">

</div>

**An open-source AI agent that takes the first shift of every incident.** It finds the cause, applies the safest fix, checks that it worked, and pages a human only when it must.

Safety rules live in code, not in the prompt. Every release has a PRD, every criterion has a test, and the agent runs for real every night.

<div align="center"><img src="docs/assets/diagrams/overview.svg" alt="Alerts go to the agent, which resolves or escalates" width="900"></div>

You decide at three gates and the agent does the rest. See [how we work](docs/sdd.md).

<div align="center"><img src="docs/assets/diagrams/ways-of-working.svg" alt="Six board columns, your three gates, the agent's steps and the check behind each" width="900"></div>

## What's new

| Release | In one line |
|---|---|
| [v0.13.0](https://github.com/murilobellatini/oncall-agent/releases/tag/v0.13.0) | No epics: PRD, spec and tasks; GitHub issues as the backlog |
| [v0.12.0](https://github.com/murilobellatini/oncall-agent/releases/tag/v0.12.0) | Leaner slides: solution, architecture and delivery pipeline first |
| [v0.11.0](https://github.com/murilobellatini/oncall-agent/releases/tag/v0.11.0) | A short README, animated transparent diagrams, browser end-to-end tests |

All releases: [CHANGELOG](CHANGELOG.md).

## Quick start

```bash
./setup.sh                          # venv, dependencies, tests
.venv/bin/python run.py --offline   # scripted demo, no key needed
.venv/bin/python run.py             # real Gemini, free key in .env
```

## The repo in one picture

<div align="center"><img src="docs/assets/diagrams/architecture.svg" alt="Architecture: specs decide, src builds in six layers, tests, scripts and CI prove, docs explain" width="900"></div>

| Folder | Its one job |
|---|---|
| [`src/`](src/README.md) | The product: `incident_agent/` with core, llm, tools, safety, report, sim |
| [`tests/`](tests/README.md) | The proof: unit, scenarios, e2e |
| [`specs/`](specs/README.md) | What and why: PRD, SPEC, releases, mocks |
| [`docs/`](docs/README.md) | Explain: pages, `site/` (slides, deck), `assets/` (generated images) |
| [`scripts/`](scripts/README.md) | Tooling: checks, generators, hooks, publish |
| [`.github/`](.github/README.md) | CI, release, merge queue, templates |

## Where to go

| You are | Start with |
|---|---|
| **A reviewer** | [Slides ↗](https://muriloapps.dpdns.org/downloads/oncall-agent/ "Opens an external site"), [Architecture](docs/architecture.md), [Decisions](docs/adr/README.md), [The nine tools](docs/tools.md), [Traceability](docs/traceability.md) |
| **A developer** | [Developer guide](docs/guide.md), [Guardrails and security](docs/guardrails-and-security.md) |
| **An AI coding tool** | [AGENTS.md](AGENTS.md), [Constitution](CONSTITUTION.md), [Skills](docs/skills.md) |
| **A contributor** | [Contributing](CONTRIBUTING.md), [Open decisions](https://github.com/murilobellatini/oncall-agent/issues), [PRD per release](specs/releases/README.md) |
| **Product and strategy** | [PRD](specs/PRD.md), [Market benchmark](docs/interview/market-benchmark.md), [Reading the numbers](docs/metrics-explained.md) |

## License

Apache-2.0, see [LICENSE](LICENSE). Links marked ↗ leave this repo.
