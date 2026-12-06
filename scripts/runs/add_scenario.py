#!/usr/bin/env python3
"""Add a scenario end to end with one command: check, simulate, journey page, benchmark, run pages, summary, deck.

Offline by default (the scripted model, free, seconds, no key); --live runs the real model (cents per run).
Idempotent: saved runs and pages are skipped, files are written only when their text changes, so a repeat says
"nothing to do" and a changed input only adds what is new. --force redoes the runs and pages.

Usage: scripts/dev.sh add <scenario-file-or-name> [--model M] [--runs N] [--live] [--judge] [--publish] [--force]
       [--dry-run]
"""

from __future__ import annotations

import contextlib
import io
import json
import re
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "runs"))
sys.path.insert(0, str(ROOT / "scripts" / "deck"))

from incident_agent.core.agent import Agent  # noqa: E402
from incident_agent.evaluation import config, summary  # noqa: E402
from incident_agent.evaluation.bench import MakeLLM  # noqa: E402
from incident_agent.evaluation.compare import golden_state  # noqa: E402
from incident_agent.evaluation.run import run_and_judge  # noqa: E402
from incident_agent.journey.build import build_case  # noqa: E402
from incident_agent.journey.cli import PI_BASE  # noqa: E402
from incident_agent.journey.runs import render_runs  # noqa: E402
from incident_agent.journey.samples import DEFAULT_MODEL  # noqa: E402
from incident_agent.llm.gemini import LLMError  # noqa: E402
from incident_agent.llm.scripted import ScriptedLLM, script_for  # noqa: E402
from incident_agent.report.schema import IncidentReport  # noqa: E402
from incident_agent.sim.scenario_file import ScenarioError, load_file  # noqa: E402
from incident_agent.sim.scenarios import register, scenarios  # noqa: E402
from incident_agent.sim.world import World  # noqa: E402

DECK = PI_BASE.rsplit("/", 1)[0] + "/deck.html"
FLAGS = {"--live", "--judge", "--publish", "--force", "--dry-run"}
VALUED = {"--model", "--runs"}
MODEL_RE = re.compile(r"[a-z0-9][a-z0-9.\-]{0,63}")
STEPS = ("check", "simulate", "journey", "benchmark", "run pages", "summary", "deck", "publish")


class Failed(Exception):
    """A step that cannot go on; the message says why."""


def parse(argv: list[str]) -> tuple[dict[str, Any], list[str]]:
    """The options and every usage problem at once."""
    o: dict[str, Any] = {"flags": {a for a in argv if a in FLAGS}, "model": "", "runs": config.RUNS, "target": ""}
    problems, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a in VALUED:
            v = argv[i + 1] if i + 1 < len(argv) else ""
            o[a[2:]] = v
            i += 1
        elif a.startswith("--") and a not in FLAGS:
            problems.append(f"{a}: unknown option; allowed: {' '.join(sorted(FLAGS | VALUED))}")
        elif not a.startswith("--"):
            o["target"] = o["target"] or a
        i += 1
    live = "--live" in o["flags"]
    o["model"] = o["model"] or (DEFAULT_MODEL if live else config.OFFLINE)
    if not o["target"]:
        problems.append("a scenario file or name is needed: scripts/dev.sh add my.json")
    if not MODEL_RE.fullmatch(o["model"]) or (not live and o["model"] != config.OFFLINE):
        problems.append(f"--model {o['model']!r}: a real model needs --live (offline is {config.OFFLINE})")
    if not str(o["runs"]).isdigit() or int(o["runs"]) < 1:
        problems.append(f"--runs {o['runs']!r}: needs a number of 1 or more")
    return o, problems


def put(path: Path, text: str) -> bool:
    """Write a file only when its text changes; True when it changed."""
    if path.exists() and path.read_text() == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return True


def snapshot(*paths: Path) -> list[str]:
    """The text of some files (empty when missing), to tell whether a step changed them."""
    return [p.read_text() if p.exists() else "" for p in paths]


class Add:
    """One invocation: the paths under the root, the options and the line printer."""

    def __init__(self, o: dict[str, Any], root: Path, make_llm: MakeLLM | None, out: Callable[[str], None]) -> None:
        """Keep the options; offline uses the scripted model of the scenario."""
        self.o, self.root, self.out, self.case = o, root, out, ""
        self.bench, self.journey = root / "docs" / "benchmark", root / "build" / "journey"
        self.golden_dir, self.live_dir = root / "docs" / "golden", root / "docs" / "live-runs"
        self.live, self.force = "--live" in o["flags"], "--force" in o["flags"]
        self.make_llm = make_llm
        self.last_run = 0
        self.report: IncidentReport | None = None

    def llm(self) -> MakeLLM:
        """The model maker: the one given (tests, live) or the scripted model of this scenario."""
        if self.make_llm:
            return self.make_llm
        sc = scenarios()[self.case]
        return lambda model, key: ScriptedLLM(script_for(self.case, sc.rollback_fails, sc))

    def check(self) -> tuple[str, str, bool]:
        """Load the file (every problem at once) or the name; copy a new file into scenarios/ and register it."""
        target = self.o["target"]
        folder = self.root / "scenarios"
        if target.endswith(".json") or Path(target).exists():
            try:
                sc = load_file(target)
            except ScenarioError as e:
                raise Failed(str(e)) from e
            dest = folder / f"{sc.name}.json"
            changed = Path(target).resolve() != dest.resolve() and put(dest, Path(target).read_text())
        elif (folder / f"{target}.json").exists():
            sc, changed = load_file(folder / f"{target}.json"), False
        else:
            raise Failed(f"unknown scenario {target!r}. Valid: {' '.join(sorted(scenarios()))} or a .json file")
        register(sc)
        self.case = sc.name
        return (
            "ok",
            f"{sc.name}: {sc.description}" + (f" (saved as scenarios/{sc.name}.json)" if changed else ""),
            changed,
        )

    def simulate(self) -> tuple[str, str, bool]:
        """Run the scenario once (scripted offline, the model with --live); a saved report is reused unless forced."""
        if self.live and self.make_llm is None:
            self.make_llm = _live_llm(self.root)
        saved = self.journey / self.case / "report.json"
        if saved.exists() and not self.force:
            self.report = IncidentReport.from_dict(json.loads(saved.read_text()))
            return "ok", f"saved run reused ({self.report.status}; --force reruns it)", False
        self.report = Agent(World(scenarios()[self.case]), self.llm()(self.o["model"], 0), out=lambda s: None).run()
        return "ok", f"{self.report.status} in {self.report.meta.get('steps')} steps ({self.o['model']})", False

    def page(self) -> tuple[str, str, bool]:
        """The journey page of the run: build/journey/<case>/, written only when it changed."""
        if self.report is None:
            raise Failed("no run to render")
        j = build_case(self.report, self.case)
        folder = self.journey / self.case
        texts = {**j.files, "report.json": json.dumps(self.report.to_dict(), indent=2) + "\n"}
        changed = [n for n, t in texts.items() if put(folder / n, t)]
        return "ok", str(folder / "report.html") + (" (written)" if changed else " (unchanged)"), bool(changed)

    def benchmark(self) -> tuple[str, str, bool]:
        """N runs of this scenario and model; saved runs are skipped (no model call), --force reruns them."""
        before = sorted(p.name for p in (self.bench / "runs" / self.o["model"] / self.case).glob("*.json"))
        lines: list[str] = []
        code = run_and_judge(
            [self.o["model"]], [self.case], int(self.o["runs"]), self.llm(), self.bench, self.live_dir,
            force=self.force, judge=self.live and "--judge" in self.o["flags"], say=lines.append,
            golden_dir=self.golden_dir, any_model=True, pause=float(3 * self.live),
        )  # fmt: skip
        folder = self.bench / "runs" / self.o["model"] / self.case
        saved = sorted(int(p.stem) for p in folder.glob("[0-9]*.json") if p.name.count(".") == 1)
        self.last_run = saved[-1] if saved else 0
        if code or len(saved) < int(self.o["runs"]):
            raise Failed("; ".join(x for x in lines if "FAILED" in x or "unknown" in x) or f"exit {code}")
        new = len(sorted(p.name for p in folder.glob("*.json"))) - len(before)
        changed = new > 0 or (self.force and bool(saved))
        return (
            "ok",
            f"{len(saved)} runs of {self.o['model']} saved ({'new or redone' if changed else 'all skipped'})",
            changed,
        )

    def run_pages(self) -> tuple[str, str, bool]:
        """One journey page per saved run of this scenario, with the model chip and the Evaluation tab."""
        done, skipped = render_runs(self.bench, self.journey, self.force, lambda s: None, only_case=self.case)
        return "ok", f"{done} rendered, {skipped} already there", done > 0

    def summary(self) -> tuple[str, str, bool]:
        """docs/benchmark summary and table; a scenario without a golden shows results without pass or fail."""
        files = (self.bench / "summary.json", self.root / "docs" / "benchmark.md")
        before = snapshot(*files)
        summary.write(self.bench, doc=files[1], golden_dir=self.golden_dir, sample_model=DEFAULT_MODEL)
        changed = snapshot(*files) != before
        if golden_state(self.case, self.golden_dir)[1] is None:
            run = f"docs/benchmark/runs/{self.o['model']}/{self.case}/1.json"
            return (
                "warn",
                f"no golden for {self.case}, no pass or fail; dev.sh golden {self.case} --from {run} (owner approves)",
                changed,
            )
        return "ok", "summary.json and docs/benchmark.md" + (" updated" if changed else " unchanged"), changed

    def deck(self, build: Callable[[], None]) -> tuple[str, str, bool]:
        """Rebuild the deck data (slide 6 tabs, cards and rows come from the files)."""
        data = self.root / "docs" / "site" / "deck-data.js"
        before = snapshot(data)
        with contextlib.redirect_stdout(io.StringIO()):
            build()
        changed = snapshot(data) != before
        return "ok", "docs/site/deck-data.js" + (" updated" if changed else " unchanged"), changed

    def links(self) -> list[str]:
        """The new row on slide 6 and the journey page of the last run."""
        m, c, n = self.o["model"], self.case, self.last_run
        return [
            f"slide 6 row: {DECK}#quality/{c}/{m}  (local: docs/site/deck.html#quality/{c}/{m})",
            f"run journey: {PI_BASE}/runs/{m}/{c}/{n}/report.html  (local: build/journey/runs/{m}/{c}/{n}/report.html)",
        ]


def _make_deck() -> None:
    """The real deck build of the repo."""
    import make_deck

    make_deck.main()


def _publish(root: Path, dry: bool) -> bool:
    """The sudo-free publish script of the journey command."""
    from incident_agent.journey.cli import _publish as pub

    return pub(root, dry)


def _live_llm(root: Path) -> MakeLLM:
    """A real client pinned to one model; the key comes from the env or .env and is never printed."""
    from benchmark import pinned
    from regen_samples import load_key

    from incident_agent.llm.gemini import env_keys

    load_key(root / ".env")
    if not env_keys():
        raise Failed("--live needs GEMINI_API_KEY (env var or .env); without --live it runs offline for free")
    return pinned


def main(
    argv: list[str],
    root: Path = ROOT,
    make_llm: MakeLLM | None = None,
    deck: Callable[[], None] = _make_deck,
    publish: Callable[[Path, bool], bool] = _publish,
    out: Callable[[str], None] = print,
) -> int:
    """Run the steps in order, one line each; a failing step stops the rest and names itself. Exit code."""
    o, problems = parse(argv)
    out("== add")
    if problems:
        out(f"  {'failed':<7} {'check':<10} {len(problems)} problem{'s' * (len(problems) != 1)}, nothing ran")
        for p in problems:
            out(f"          {p}")
        return 2
    if "--dry-run" in o["flags"]:
        out(f"  dry run of {o['target']} with {o['model']} x {o['runs']}: would run {', '.join(STEPS[:7])}")
        return 0
    a = Add(o, root, make_llm, out)
    steps: list[tuple[str, Callable[[], tuple[str, str, bool]]]] = [
        ("check", a.check), ("simulate", a.simulate), ("journey", a.page), ("benchmark", a.benchmark),
        ("run pages", a.run_pages), ("summary", a.summary), ("deck", lambda: a.deck(deck)),
    ]  # fmt: skip
    if "--publish" in o["flags"]:
        steps.append(("publish", lambda: _published(publish(root, False))))
    return _run(steps, a, out)


def _published(ok: bool) -> tuple[str, str, bool]:
    """The line of the publish step."""
    return ("ok", "pages and deck published", True) if ok else ("failed", "publish failed", False)


def _one(step: Callable[[], tuple[str, str, bool]]) -> tuple[str, str, bool]:
    """Run one step; a known failure becomes a failed line, not a traceback."""
    try:
        return step()
    except (Failed, ScenarioError, LLMError) as e:
        return "failed", str(e), False


def _run(steps: list[tuple[str, Callable[[], tuple[str, str, bool]]]], a: Add, out: Callable[[str], None]) -> int:
    """Each step in order; the summary line says what changed or "nothing to do"."""
    changed, counts = 0, {"ok": 0, "warn": 0, "failed": 0}
    for i, (name, step) in enumerate(steps):
        state, msg, did = _one(step)
        counts[state] += 1
        changed += did
        out(f"  {state:<7} {name:<10} {msg}")
        if state == "failed":
            rest = [n for n, _ in steps[i + 1 :]]
            out(f"stopped at {name}" + (f"; not run: {', '.join(rest)}" if rest else ""))
            return 1
    for line in a.links():
        out(f"  {line}")
    what = f"{changed} step{'s' * (changed != 1)} changed files" if changed else "nothing to do"
    out(f"{len(steps)} steps: {counts['ok']} ok, {counts['warn']} warn, 0 failed; {what}")
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
