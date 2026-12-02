#!/usr/bin/env bash
# One-command setup: venv, dependencies, API key, tests. Usage: ./setup.sh [path-to-env-file-with-GEMINI_API_KEY]
set -euo pipefail
cd "$(dirname "$0")"

python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt

if [ ! -f .env ]; then
  src="${1:-}"
  if [ -n "$src" ] && [ -f "$src" ] && grep -q '^GEMINI_API_KEY=' "$src"; then
    grep '^GEMINI_API_KEY=' "$src" > .env
    echo "Key copied from $src into .env (git-ignored)."
  elif [ -n "${GEMINI_API_KEY:-}" ]; then
    echo "GEMINI_API_KEY=$GEMINI_API_KEY" > .env
    echo "Key taken from the environment into .env (git-ignored)."
  else
    echo "No key yet. Get a free one at https://aistudio.google.com/apikey, then run:"
    echo "  echo 'GEMINI_API_KEY=your-key' > .env"
  fi
fi

echo "Running tests (no network, no cost)..."
.venv/bin/python -m pytest -q
echo
echo "Ready. Try:  .venv/bin/python run.py                      (real Gemini)"
echo "             .venv/bin/python run.py --offline            (no key needed, scripted demo)"
echo "             .venv/bin/python run.py --scenario rollback_fails"
