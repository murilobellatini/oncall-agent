#!/usr/bin/env bash
# Point git at the versioned hooks (isolation: red tests cannot be pushed).
cd "$(git rev-parse --show-toplevel)" || exit 1
. scripts/lib/ui.sh
step install hooks
if chmod +x scripts/hooks/*; then ok "hook files are executable"; else fail "chmod scripts/hooks"; fi
if git config core.hooksPath scripts/hooks; then ok "core.hooksPath = scripts/hooks"; else fail "git config core.hooksPath"; fi
summary
