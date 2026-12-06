#!/usr/bin/env python3
"""CLI: python run.py [--scenario NAME | --scenario-file FILE] [--offline] [--model NAME] [--max-steps N] [...]"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))

from incident_agent.clock import stamped  # noqa: E402
from incident_agent.core.agent import Agent  # noqa: E402
from incident_agent.core.prompts import ALERTS  # noqa: E402
from incident_agent.core.recorder import Recorder, RecordingAgent, RecordingLLM, cut, scrub  # noqa: E402
from incident_agent.journey.page import render_page  # noqa: E402
from incident_agent.llm.gemini import GeminiClient, LLMError  # noqa: E402
from incident_agent.llm.scripted import ScriptedLLM, script_for  # noqa: E402
from incident_agent.report.render import render  # noqa: E402
from incident_agent.report.term import legend  # noqa: E402
from incident_agent.safety.policy import Policy  # noqa: E402
from incident_agent.settings import source_of  # noqa: E402
from incident_agent.sim.scenario_file import ScenarioError, load_file  # noqa: E402
from incident_agent.sim.scenarios import register, scenarios  # noqa: E402
from incident_agent.sim.world import World  # noqa: E402


def load_dotenv(path: Path) -> dict[str, str]:
    """Tiny .env reader (KEY=VALUE); never overrides real env vars. Returns what the file holds."""
    found: dict[str, str] = {}
    if not path.exists():
        return found
    for line in path.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            found[k.strip()] = v.strip().strip("'\"")
            os.environ.setdefault(k.strip(), found[k.strip()])
    return found


def settings_lines(
    shell: dict[str, str], dotenv: dict[str, str], flag: str | None, llm_model: str, timeout: float
) -> list[str]:
    """The start lines that say where the model and the timeout come from, plus a warning if the shell hides .env."""
    value, origin, warning = source_of("GEMINI_MODEL", shell, dotenv, flag)
    tvalue, torigin, twarning = source_of("GEMINI_TIMEOUT", shell, dotenv)
    out = [f"  model {value or llm_model} ({origin if value else 'default'})", f"  timeout {timeout:g}s ({torigin})"]
    return out + [f"  warn    {w}" for w in (warning, twarning) if w]


VERBOSITY = ("quiet", "normal", "full")


def trigger_lines(world: World) -> list[str]:
    """What starts the run: the scenario alerts and the deploy, then the start of the reasoning loop."""
    sc = world.scenario
    lines = ["TRIGGER: alerts fired at 03:14 UTC"] + [f"  alert  {x}" for x in ALERTS]
    lines.append(f"  deploy {world.culprit} {sc.deploy_version} at 03:{world.deploy_min:02d} UTC")
    return [*lines, "REASONING LOOP: the agent starts investigating, one step at a time", ""]


class EchoLLM:
    """Wraps the model client and prints each request and response live (full level); the log scrubs keys."""

    def __init__(self, llm: object) -> None:
        """Wrap `llm`."""
        self.llm, self.n = llm, 0

    def __getattr__(self, name: str) -> object:
        """Anything but `generate` is the wrapped client's."""
        return getattr(self.llm, name)

    def generate(self, system: str, history: list, decls: list, only: list[str] | None = None) -> object:
        """Print what is sent, ask the model, print what comes back."""
        self.n += 1
        req = {"system": system, "history": history, "tools": [d.get("name") for d in decls], "only": only}
        print(f"--- model call {self.n}: request ---\n" + scrub(json.dumps(cut(req), indent=2, default=str)))
        resp = self.llm.generate(system, history, decls, only)  # type: ignore[attr-defined]
        out = {"content": resp.content, "usage": dict(resp.usage)}  # type: ignore[attr-defined]
        print(f"--- model call {self.n}: response ---\n" + scrub(json.dumps(cut(out), indent=2, default=str)))
        return resp


def approver(name: str, args: dict) -> bool:
    """Ask the person at the terminal to approve a risky action; only a y approves."""
    return input(f"APPROVE {name}({args})? [y/N] ").strip().lower() == "y"


def params(a: argparse.Namespace) -> dict[str, object]:
    """The options of the run, for the verbose log."""
    return {
        "max_steps": a.max_steps,
        "model": a.model,
        "offline": a.offline,
        "require_approval": a.require_approval,
        "scenario_file": a.scenario_file,
    }


def main() -> int:
    """Parse the options, run one scenario and write its report; return the exit code."""

    names = sorted(scenarios())
    ap = argparse.ArgumentParser(
        add_help=False,
        prog="run.py",
        description="Run the incident agent against one scenario and save a report.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            f"Scenarios: {', '.join(names)}\n\n"
            "Examples:\n"
            "  python run.py --scenario clean\n"
            "  python run.py --scenario injection --offline\n"
            "  python run.py --scenario-file scenarios/examples/my.json\n"
        ),
    )
    src = ap.add_argument_group("Scenario (pick one)")
    which = src.add_mutually_exclusive_group()
    which.add_argument(
        "--scenario",
        default="clean",
        choices=names,
        metavar="NAME",
        help="built-in scenario, default: clean (see list below)",
    )
    which.add_argument(
        "--scenario-file", default=None, metavar="FILE", help="custom scenario JSON, see scenarios/examples/"
    )
    opts = ap.add_argument_group("Options")
    opts.add_argument("-h", "--help", action="help", help="show this help message and exit")
    opts.add_argument("--offline", action="store_true", help="scripted fake LLM (demo only, NOT a real model)")
    opts.add_argument("--model", default=None, metavar="NAME", help="model name (overrides GEMINI_MODEL)")
    opts.add_argument("--max-steps", type=int, default=12, metavar="N", help="stop after N agent steps (default: 12)")
    opts.add_argument(
        "--require-approval",
        nargs="*",
        default=[],
        metavar="TOOL",
        help="tool names that need a human y/N before running",
    )
    opts.add_argument(
        "--verbosity",
        choices=VERBOSITY,
        default="normal",
        help="quiet: result only, no verbose.json; normal: trigger, reasoning, decisions, tool calls, report "
        "(default); full: normal plus every model call, request and response",
    )
    opts.add_argument("--quiet", action="store_true", help="same as --verbosity quiet")
    a = ap.parse_args()
    if a.quiet:
        a.verbosity = "quiet"
    if a.scenario_file:
        try:
            loaded = load_file(a.scenario_file)
        except ScenarioError as e:
            print(e, file=sys.stderr)
            return 2
        register(loaded)
        a.scenario = loaded.name
    shell = dict(os.environ)
    dotenv = load_dotenv(ROOT / ".env")
    try:
        llm = (
            ScriptedLLM(script_for(a.scenario, scenarios()[a.scenario].rollback_fails, scenarios()[a.scenario]))
            if a.offline
            else GeminiClient(model=a.model)
        )
    except LLMError as e:
        print(e, file=sys.stderr)
        return 2
    policy = Policy(max_steps=a.max_steps, approval_required=frozenset(a.require_approval))
    where = f" (file {a.scenario_file})" if a.scenario_file else ""
    print(stamped(f"scenario={a.scenario}{where} llm={'OFFLINE-SCRIPT' if a.offline else llm.model}"))
    if not a.offline:
        print("\n".join(stamped(ln) for ln in settings_lines(shell, dotenv, a.model, llm.model, llm.timeout)))
    print(stamped(legend()), end="\n\n")
    world = World(scenarios()[a.scenario])
    if a.verbosity != "quiet":
        print("\n".join(stamped(ln) if ln else ln for ln in trigger_lines(world)))
    rec = None if a.verbosity == "quiet" else Recorder(a.scenario, params(a), world)
    agent = Agent(world, llm, policy, approver, progress=print)
    if rec:
        seen = EchoLLM(llm) if a.verbosity == "full" else llm
        agent = RecordingAgent(world, RecordingLLM(seen, rec), policy, approver, progress=print)
        agent.recorder = rec
    try:
        report = agent.run()
    except LLMError as e:
        print(f"LLM unavailable: {e}", file=sys.stderr)
        return 3
    print("\n" + render(report))
    folder = ROOT / "runs" / f"{a.scenario}-{time.strftime('%Y%m%d-%H%M%S')}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "report.json").write_text(json.dumps(report.to_dict(), indent=2) + "\n")
    names = ["report.json", "report.html"]
    if rec:
        rec.write(folder / "verbose.json")
        names.append("verbose.json")
    raw = ["report.json", "verbose.json"] if rec else None
    (folder / "report.html").write_text(render_page(report, raw_files=raw))
    for name in names:
        print(f"saved {(folder / name).relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
