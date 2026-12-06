#!/usr/bin/env bash
# The one place for the commands people run: setup, run, test, check, report, bundle. CI, hooks and skills call this.
# Usage: scripts/dev.sh <command> [args]     DEV_DRY=1 prints the commands instead of running them.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-}"
# A new git worktree has no .venv: use its own, else the main checkout's, else python3.
main_root="$(cd "$(git rev-parse --git-common-dir)/.." && pwd)"
if [ -z "$PY" ]; then
  PY=python3
  for d in . "$main_root"; do [ -x "$d/.venv/bin/python" ] && { PY="$d/.venv/bin/python"; break; }; done
fi
ENV_FILE="${DEV_ENV_FILE:-.env}"

. scripts/lib/ui.sh

go() { if [ "${DEV_DRY:-0}" = 1 ]; then echo "+ $*"; else "$@"; fi; }

usage() {
  cat <<'USAGE'
Usage: scripts/dev.sh <command> [args]
  setup [envfile] [--dev]   venv, packages, key into .env (see .env.example)
  run <scenario> [--offline]   one incident; --offline needs no key; or --scenario-file my.json (see scenarios --new)
  python <args>             run python from the venv (own or main checkout's); hooks use it
  test                      all tests, no network, no cost
  check [lint|types|trace]  lint, types and the criterion-to-test report (all three by default)
  report [scenario]         incident report of the last saved run
  bundle [outdir]           docs and source in one .txt file outside the repo, for NotebookLM
  scenarios [--new]         list the scenarios (name, description); --new says how to write one as JSON
  journey [case] [--scenario-file F] [--live] [--publish]   chat, report, issue and email per case; --help says more
  samples [--model M|--all] [--force] [--scenario-file F] [case ...]   live runs by hand (cents each), saved ones skipped
  golden [case --from run.json]   redo the scripted golden runs offline (free), or make one from a run (owner approves)
  benchmark [--model M] [--case C|--scenario-file F] [--runs N] [--force] [--judge]   real runs vs golden by hand (cents), saved ones skipped
  add <file-or-name> [--model M] [--runs N] [--live] [--judge] [--publish] [--force] [--dry-run]   scenario to journey, benchmark and slide 6, offline and free by default
USAGE
  echo "Scenarios: $(scenario_names)"
}

scenario_names() { PYTHONPATH=src "$PY" -c 'from incident_agent.sim.scenarios import scenarios; print(*sorted(scenarios()))'; }

# sr <name> <command...>: one step, one line. A dry run prints the command; a failure shows the output.
sr() {
  local name=$1 out; shift
  if [ "${DEV_DRY:-0}" = 1 ]; then echo "+ $*"; ok "$name"; return; fi
  if out=$("$@" 2>&1); then ok "$name${SR_LAST:+: $(tail -n1 <<<"$out")}"; else fail "$name"; sed 's/^/          /' <<<"$out" | tail -n 30; fi
}

scenarios() {
  if [ "${1:-}" = --new ]; then
    cat <<'NEW'
To add a scenario, write a JSON file (name and description are required, the rest is optional):
  1. Copy scenarios/examples/payment-bad-deploy.json to my.json and change it.
  2. Offline, free:   scripts/dev.sh run --scenario-file my.json --offline
  3. Live, cents:     scripts/dev.sh run --scenario-file my.json
  4. Report page:     scripts/dev.sh journey --scenario-file my.json [--live]
  Also: samples and benchmark take --scenario-file. A wrong file lists every problem and runs nothing.
  Details: docs/run-it-yourself.md. The default scenarios are the files in scenarios/.
NEW
    return
  fi
  PYTHONPATH=src "$PY" -c 'from incident_agent.sim.scenarios import scenarios
for n, s in sorted(scenarios().items()):
    print(f"{n:<16} {s.description}")'
  echo "New one: scripts/dev.sh scenarios --new"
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
  case " $* " in
    *" --scenario-file "*) scenario="" ;;
    *) names="$(scenario_names)"
       case " $names " in *" $scenario "*) ;; *) echo "unknown scenario '$scenario'. Valid: $names" >&2; exit 2 ;; esac
       shift || true ;;
  esac
  case " $* " in
    *" --offline "*) ;;
    *) [ -n "${GEMINI_API_KEY:-}" ] || grep -qs '^GEMINI_API_KEY=' "$ENV_FILE" || {
      echo "No GEMINI_API_KEY. Add --offline for the scripted run, or get a free key: https://aistudio.google.com/apikey" >&2
      exit 1
    } ;;
  esac
  if [ -n "$scenario" ]; then go "$PY" run.py --scenario "$scenario" "$@"; else go "$PY" run.py "$@"; fi
}

check() {
  local what="${1:-all}"
  step check
  if [ "$what" = all ] || [ "$what" = lint ]; then
    sr "ruff check" "$PY" -m ruff check .
    sr "ruff format" "$PY" -m ruff format --check .
    sr docstrings "$PY" scripts/check_docstrings.py
    sr nesting "$PY" scripts/check_nesting.py
    sr "typed shapes" "$PY" scripts/check_typed_shapes.py
    sr "legacy names" "$PY" scripts/check_legacy_names.py
  fi
  if [ "$what" = all ] || [ "$what" = types ]; then sr mypy "$PY" -m mypy; fi
  if [ "$what" = all ] || [ "$what" = trace ]; then sr "trace report" "$PY" scripts/trace_report.py; fi
  summary
}

test_all() {
  step test
  SR_LAST=1 sr pytest "$PY" -m pytest -q --junitxml=.junit.xml "$@"
  summary
}

cmd="${1:-}"
[ $# -gt 0 ] && shift
case "$cmd" in
  setup) setup "$@" ;;
  run) run "$@" ;;
  test) test_all "$@" ;;
  check) check "$@" ;;
  python) exec "$PY" "$@" ;;
  report) go "$PY" scripts/show_report.py "$@" ;;
  bundle) go "$PY" scripts/bundle_docs.py "$@" ;;
  scenarios) scenarios "$@" ;;
  journey) go "$PY" scripts/journey.py "$@" ;;
  samples) go "$PY" scripts/regen_samples.py "$@" ;;
  golden) go "$PY" scripts/regen_golden.py "$@" ;;
  benchmark) go "$PY" scripts/benchmark.py "$@" ;;
  add) go "$PY" scripts/add_scenario.py "$@" ;;
  *) usage >&2; exit 2 ;;
esac
