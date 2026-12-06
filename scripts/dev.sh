#!/usr/bin/env bash
# The one place for the commands people run: setup, run, test, check, scenarios, journey, samples, golden, benchmark. CI, hooks and skills call this.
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

Dev tool for the incident agent: set up, test, run and evaluate incident scenarios.

Setup:
  setup [envfile] [--dev]       Set up venv, packages, and .env key (see .env.example)
  python <args>                 Run Python inside the project venv

Testing (Free & Offline):
  test                          Run all offline tests
  check [lint|types|trace]      Run lint, type checks, and test report
  scenarios [--new]             List scenarios (or show how to create one)
  run <scenario> [options]      Run one incident

Evaluation (Paid / Live API):
  golden [case] [--from F]      Redo offline golden runs (free), or make one from a run
  journey [case] [options]      Generate chat, report, issue, and email per case
  samples [case ...] [options]  Run live models by hand (cents each)
  benchmark [options]           Compare real runs against golden runs (cents)
  add <file|name> [options]     Add a scenario to journey, benchmark, and slide 6

Options:
  --offline           run: no API key needed
  --scenario-file F   run, journey, samples, benchmark: use your own scenario JSON
  --from F            golden: make a golden run from a saved run (e.g. run.json)
  --model M           samples, benchmark, add: pick one model
  --all               samples: all models
  --case C            benchmark: one case only
  --runs N            benchmark, add: runs per case
  --live              journey, add: use a real model (costs money)
  --judge             benchmark, add: score runs with a judge
  --publish           journey, add: publish the result
  --force             samples, benchmark, add: redo saved runs
  --dry-run           add: show what would happen, change nothing

Examples:
  scripts/dev.sh run clean --offline
  scripts/dev.sh run --scenario-file my.json
  scripts/dev.sh benchmark --model M --runs 3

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
    sr docstrings "$PY" scripts/checks/check_code.py docstrings
    sr nesting "$PY" scripts/checks/check_code.py nesting
    sr "typed shapes" "$PY" scripts/checks/check_typed_shapes.py
    sr "legacy names" "$PY" scripts/checks/check_code.py legacy
  fi
  if [ "$what" = all ] || [ "$what" = types ]; then sr mypy "$PY" -m mypy; fi
  if [ "$what" = all ] || [ "$what" = trace ]; then sr "trace report" "$PY" scripts/checks/trace_report.py; fi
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
  scenarios) scenarios "$@" ;;
  journey) go env PYTHONPATH=src "$PY" -m incident_agent.journey.cli "$@" ;;
  samples) go "$PY" scripts/runs/regen_samples.py "$@" ;;
  golden) go "$PY" scripts/runs/regen_golden.py "$@" ;;
  benchmark) go "$PY" scripts/runs/benchmark.py "$@" ;;
  add) go "$PY" scripts/runs/add_scenario.py "$@" ;;
  -h|--help|help) usage ;;
  *) usage >&2; exit 2 ;;
esac
