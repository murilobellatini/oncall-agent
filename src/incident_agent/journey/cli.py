"""`scripts/dev.sh journey`: render every case, check it, and publish the reports to the Pi (the logic, testable)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from collections.abc import Callable, Mapping
from pathlib import Path

from incident_agent.journey import cases
from incident_agent.journey.build import Journey, build_case
from incident_agent.journey.checks import case_problems
from incident_agent.journey.runs import render_runs
from incident_agent.report.schema import IncidentReport
from incident_agent.sim.scenario_file import ScenarioError, use_files

PI_BASE = "https://muriloapps.dpdns.org/downloads/oncall-agent/journey"
HINT = "run another case: scripts/dev.sh journey <case> [--live]   (--help explains how to add one)"
HELP = f"""Usage: scripts/dev.sh journey [<case> ...] [--scenario-file PATH] [--live] [--publish [--dry-run]] [--out DIR]

Renders chat message, report (HTML and Markdown), follow-up issue and email for each case into
build/journey/<case>/ and checks the assignment items, writing limits, order of steps and links.
With no case it renders every case: the committed sample runs and every scenario in the code.

  <case>        a scenario name (see: scripts/dev.sh scenarios)
  --scenario-file PATH  your own scenario as a JSON file (see scenarios/examples/); runs offline, or live with --live
  --live        run the real model for the named case(s); needs GEMINI_API_KEY (free key: {cases.FREE_KEY})
  --scripted    run every scenario fresh with its script, not from the committed sample (what CI adds)
  --offline     the default, spelled out: no key, no cost (only --live calls the real model)
  --runs        also render a page for every saved benchmark run into <out>/runs/<model>/<case>/<n>/ (skips pages already there; --force redoes them)
  --publish     copy build/journey/ to the Pi site with scripts/publish_pi.sh (no sudo) and print each report link
  --dry-run     with --publish: stage and print the links, publish nothing
  --out DIR     write somewhere else (default build/journey)
  --help        this text

Run other cases:
  1. Write a scenario as JSON (scripts/dev.sh scenarios --new says how), for example my.json.
  2. scripts/dev.sh journey --scenario-file my.json            offline, scripted, free
  3. scripts/dev.sh journey --scenario-file my.json --live     the real model, a few cents with a paid key
"""


def _key(root: Path, env: Mapping[str, str]) -> str:
    """The Gemini key from the environment or `.env`, empty when there is none."""
    if env.get("GEMINI_API_KEY"):
        return env["GEMINI_API_KEY"]
    path = root / ".env"
    lines = path.read_text().splitlines() if path.exists() else []
    return next((x.split("=", 1)[1].strip().strip("'\"") for x in lines if x.startswith("GEMINI_API_KEY=")), "")


def _write(j: Journey, report: IncidentReport, folder: Path) -> None:
    """Write the outputs of one case, and its report as JSON."""
    import json

    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    for name, text in j.files.items():
        (folder / name).write_text(text)
    (folder / "report.json").write_text(json.dumps(report.to_dict(), indent=2) + "\n")


def _say(line: str) -> None:
    """Print one line at once, so it stays in order with the output of the publish script."""
    print(line, flush=True)


def _publish(root: Path, dry: bool) -> bool:
    """Run the sudo-free publish script of the repo."""
    cmd = [str(root / "scripts" / "publish_pi.sh"), *(["--dry-run"] if dry else [])]
    return subprocess.run(cmd, cwd=root, check=False).returncode == 0  # noqa: S603


def main(
    argv: list[str],
    root: Path = cases.ROOT,
    env: Mapping[str, str] | None = None,
    publish: Callable[[Path, bool], bool] = _publish,
    live: Callable[[str, str], IncidentReport] = cases.run_live,
    out: Callable[[str], None] = _say,
) -> int:
    """Run the command; returns the exit code (0 all ok, 1 a case failed, 2 bad usage)."""
    env = os.environ if env is None else env
    if "--help" in argv or "-h" in argv:
        out(HELP)
        return 0
    try:
        argv, files = use_files(argv)
    except ScenarioError as e:
        out(str(e))
        return 2
    flags = {a for a in argv if a.startswith("--")}
    names = [a for a in argv if not a.startswith("--") and a != _opt(argv, "--out")] + files
    unknown = [n for n in names if n not in cases.case_names()]
    if unknown:
        out(f"unknown case {unknown[0]!r}. Valid: {' '.join(cases.case_names())}")
        return 2
    key = _key(root, env)
    if "--live" in flags and not names:
        out("--live needs a case name: scripts/dev.sh journey <case> --live")
        return 2
    if "--live" in flags and not key:
        out(f"No GEMINI_API_KEY. Free key: {cases.FREE_KEY}  then: echo 'GEMINI_API_KEY=your-key' > .env")
        return 1
    folder = Path(_opt(argv, "--out") or root / "build" / "journey")
    publishing = bool(flags & {"--publish", "--dry-run"})
    out("== journey")
    if flags & {"--runs", "--publish"}:
        render_runs(root / "docs" / "benchmark", folder, "--force" in flags, out)
    failed = 0
    for name in names or cases.case_names():
        report = (
            live(name, key)
            if "--live" in flags
            else cases.report_for(name, scripted="--scripted" in flags or name in files)
        )
        j = build_case(report, name)
        problems = case_problems(report, j)
        _write(j, report, folder / name)
        link = f"{PI_BASE}/{name}/report.html" if publishing else str(folder / name / "report.html")
        out(f"  {'failed' if problems else 'ok':<7} {name:<16} {report.status:<10} {report.severity:<9} {link}")
        for p in problems:
            out(f"          {p}")
        failed += bool(problems)
    total = len(names or cases.case_names())
    out(f"{total} cases: {total - failed} ok, {failed} failed")
    if publishing and not publish(root, "--dry-run" in flags):
        out("publish failed")
        return 1
    out(HINT)
    return 1 if failed else 0


def _opt(argv: list[str], flag: str) -> str:
    """The value after a flag, empty when the flag is absent."""
    return argv[argv.index(flag) + 1] if flag in argv and argv.index(flag) + 1 < len(argv) else ""


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
