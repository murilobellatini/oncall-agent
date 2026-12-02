#!/usr/bin/env bash
# Point git at the versioned hooks (isolation: red tests cannot be pushed).
cd "$(git rev-parse --show-toplevel)" && chmod +x scripts/hooks/* && git config core.hooksPath scripts/hooks && echo "hooks installed"
