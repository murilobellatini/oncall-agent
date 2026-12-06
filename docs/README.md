---
type: Index
title: Docs index
---
# Docs: explain the repo in pages, site and images

This index lists every file in `docs/` and what it holds. Pages sit here, the published site in `site/`, generated images in `assets/`.

| File | What |
|---|---|
| [handbook.md](handbook.md) | Presentation handbook: benchmark a scenario, add one with a golden, show a run |
| [guide.md](guide.md) | Developer guide: run options, folder map, extend live |
| [site/deck.html](site/deck.html) | The one deck, 8 slides. Rendered: [open ↗](https://muriloapps.dpdns.org/downloads/oncall-agent/ "Opens an external site"); refresh with `scripts/ci/publish_pi.sh` (`--dry-run` to check) |
| [architecture.md](architecture.md) | Diagrams: layers, loop, status decision, scenarios |
| [sequences.md](sequences.md) | Sequence diagrams: loop, start, guard, end of a run, recorder, journey, benchmark |
| [tools.md](tools.md) | The nine tools: what each does, returns, assumes and is guarded by |
| [traceability.md](traceability.md) | Each acceptance criterion, its test and pass/fail (generated) |
| [open-source.md](open-source.md) | Licence, what it is built on, credits, giving back |
| [guardrails-and-security.md](guardrails-and-security.md) | Quality and security gates from commit to runtime |
| [skills.md](skills.md) | The six work-process skills any AI tool can follow |
| [nightly.md](nightly.md) | The nightly run: when the live model runs, what a failure opens, who reacts |
| [sdd.md](sdd.md) | How I work: owner decides, AI drafts and builds; lifecycle, traceability, isolation |
| [metrics-explained.md](metrics-explained.md) | What p99, error rate, pool and memory mean; what healthy means |
| [adr/](adr/README.md) | One short record per decision: what was rejected and why |
| [interview/market-benchmark.md](interview/market-benchmark.md) | What exists (AI SRE tools), build or buy, where this repo focuses |
| [interview/industry-ai-fit.md](interview/industry-ai-fit.md) | Posting requirements mapped to this repo |
| [interview/INTERVIEW_PLAYBOOK.md](interview/INTERVIEW_PLAYBOOK.md) | Walkthrough script, curveballs, questions to ask |
| [sample-runs/](sample-runs/) | Real Gemini runs per scenario (`scripts/dev.sh samples` redoes them) |
| [reference/](reference/) | Source documents: assignment PDF, job posting, scope check |
| [assets/](assets/) | Generated images: `banners/` and `diagrams/` (`scripts/generators/make_diagrams.py --banners`, `scripts/generators/make_diagrams.py`) |
| [site/](site/) | What the Pi serves: the one deck (`scripts/ci/publish_pi.sh`) |
