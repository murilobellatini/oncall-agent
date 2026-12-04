#!/usr/bin/env bash
# The one place for the commands people run: setup, run, test, check, report, bundle. CI, hooks and skills call this.
# Usage: scripts/dev.sh <command> [args]     DEV_DRY=1 prints the commands instead of running them.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-}"
[ -n "$PY" ] || { [ -x .venv/bin/python ] && PY=.venv/bin/python || PY=python3; }
ENV_FILE="${DEV_ENV_FILE:-.env}"

go() { if [ "${DEV_DRY:-0}" = 1 ]; then echo "+ $*"; else "$@"; fi; }

usage() {
  cat <<'USAGE'
Usage: scripts/dev.sh <command> [args]
  setup [envfile] [--dev]   venv, packages, key into .env (see .env.example)
  run <scenario> [--offline]   one incident; --offline needs no key
  test                      all tests, no network, no cost
  check [lint|types|trace]  lint, types and the criterion-to-test report (all three by default)
  report [scenario]         incident report of the last saved run
  bundle [outdir]           docs and source in one .txt file outside the repo, for NotebookLM
USAGE
}

setup() {
  local envfile="" req=requirements.txt
  for a in "$@"; do
    if [ "$a" = "--dev" ]; then req=requirements-dev.txt; else envfile="$a"; fi
  done
  go python3 -m venv .venv
  go .venv/bin/pip install -q -r "$req"
  [ -f .env ] || key_into_env "$envfile"
  echo "Ready. Try: scripts/dev.sh run clean --offline"
}

key_into_env() {
  if [ -n "$1" ] && [ -f "$1" ] && grep -q '^GEMINI_API_KEY=' "$1"; then
    grep '^GEMINI_API_KEY=' "$1" > .env && echo "Key copied into .env (git-ignored)."
  elif [ -n "${GEMINI_API_KEY:-}" ]; then
    echo "GEMINI_API_KEY=$GEMINI_API_KEY" > .env && echo "Key taken from the environment into .env."
  else
    echo "No key yet. Free key: https://aistudio.google.com/apikey then: echo 'GEMINI_API_KEY=your-key' > .env"
  fi
}

run() {
  local scenario="${1:-clean}" names
  names="$(PYTHONPATH=src "$PY" -c 'from incident_agent.sim.scenarios import scenarios; print(*sorted(scenarios()))')"
  case " $names " in *" $scenario "*) ;; *) echo "unknown scenario '$scenario'. Valid: $names" >&2; exit 2 ;; esac
  shift || true
  case " $* " in
    *" --offline "*) ;;
    *) [ -n "${GEMINI_API_KEY:-}" ] || grep -qs '^GEMINI_API_KEY=' "$ENV_FILE" || {
      echo "No GEMINI_API_KEY. Add --offline for the scripted run, or get a free key: https://aistudio.google.com/apikey" >&2
      exit 1
    } ;;
  esac
  go "$PY" run.py --scenario "$scenario" "$@"
}

check() {
  local what="${1:-all}"
  if [ "$what" = all ] || [ "$what" = lint ]; then
    go "$PY" -m ruff check .
    go "$PY" -m ruff format --check .
    go "$PY" scripts/check_docstrings.py
    go "$PY" scripts/check_nesting.py
    go "$PY" scripts/check_legacy_names.py
  fi
  if [ "$what" = all ] || [ "$what" = types ]; then go "$PY" -m mypy; fi
  if [ "$what" = all ] || [ "$what" = trace ]; then go "$PY" scripts/trace_report.py; fi
}

cmd="${1:-}"
[ $# -gt 0 ] && shift
case "$cmd" in
  setup) setup "$@" ;;
  run) run "$@" ;;
  test) go "$PY" -m pytest -q "$@" ;;
  check) check "$@" ;;
  report) go "$PY" scripts/show_report.py "$@" ;;
  bundle) go "$PY" scripts/bundle_docs.py "$@" ;;
  *) usage >&2; exit 2 ;;
esac
