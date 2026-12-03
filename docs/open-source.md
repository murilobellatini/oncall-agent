---
type: Documentation
title: Open source
description: Licence, the open-source projects this repo stands on, credits, and how to contribute.
---
![open source](assets/banners/opensource.svg)

This agent is licensed Apache-2.0, stands on open-source building blocks, and is designed to be opened to the community. Anyone can use it, change it and contribute through the spec-driven path in [CONTRIBUTING.md](../CONTRIBUTING.md).

**Status:** the repository is private for now. It becomes public once the owner of the original exercise agrees, with the exercise material removed.

## What it is built on

Only two runtime and test packages are needed, so the supply chain stays small.

| Project | Licence | Used for |
|---|---|---|
| Python | PSF | the language |
| requests | Apache-2.0 | raw HTTP calls to the model, no SDK |
| pytest | MIT | all tests |
| Chromium | BSD-3 | rendering and checking the SVG visuals |

Not open source, and replaceable: the Gemini API (the model sits behind one `generate()` method) and GitHub Actions (the workflows are plain commands).

## Credits

The market study in [market-benchmark.md](interview/market-benchmark.md) credits the open-source projects that shaped the thinking: HolmesGPT (CNCF Sandbox, Apache-2.0), K8sGPT and Aurora. No code was copied from them.

## Giving back

Ideas worth sharing upstream once the repo is public: the pattern of guardrails as code outside the prompt, and harness-side verification of the outcome instead of trusting the model. Contributions go through issues and pull requests like any other.
