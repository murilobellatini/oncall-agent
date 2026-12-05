"""Read and check a scenario JSON file: every problem at once, in plain words, before anything runs."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from incident_agent.sim.data import DEPENDS_ON, SERIES
from incident_agent.sim.scenarios import Scenario, register

FOLDER = Path(__file__).resolve().parents[3] / "scenarios"
READ_TOOLS = (
    "get_service_dependencies",
    "get_recent_deployments",
    "get_error_logs",
    "get_metrics_history",
    "get_runbook",
)
STORY_ORDER = ("clean", "rollback_fails", "injection", "flaky_tools")
KEYS = ("name", "description", "deploy", "peaks", "timeouts", "rollback_blocked", "hostile_log")
DEPLOY_KEYS = ("service", "version", "previous_version", "at", "change")
NAME_RE = re.compile(r"[a-z][a-z0-9_]{0,31}")
VERSION_RE = re.compile(r"v[0-9][0-9.]*")
AT_RE = re.compile(r"03:(0[0-9]|1[0-3])")
SERIES_NAMES = [f"{s}.{m}" for s, m in SERIES]


class ScenarioError(ValueError):
    """A scenario file that cannot run; the message lists every problem."""


def default_files(folder: Path | None = None) -> list[Path]:
    """The scenario files of the repo: the four of the story first, in their order, then any other by name."""
    folder = folder or FOLDER
    first = [p for p in (folder / f"{n}.json" for n in STORY_ORDER) if p.exists() or folder == FOLDER]
    return first + sorted(set(folder.glob("*.json")) - set(first))


def _text(value: Any, key: str, limit: int, problems: list[str], required: bool = False) -> str | None:
    """A text of 1 to `limit` characters, or None with a problem noted."""
    if isinstance(value, str) and 1 <= len(value) <= limit:
        return value
    problems.append(f"{key}: must be text of 1 to {limit} characters; got {value!r}"[:200])
    return None


def _version(raw: dict[str, Any], key: str, field_name: str, out: dict[str, Any], problems: list[str]) -> None:
    """Check one version key of the deploy block."""
    if key not in raw:
        return
    v = raw[key]
    if isinstance(v, str) and VERSION_RE.fullmatch(v):
        out[field_name] = v
    else:
        problems.append(f"deploy.{key}: {v!r} is not a version; allowed: v plus digits and dots, like v2.3.1")


def _at(raw: dict[str, Any], out: dict[str, Any], problems: list[str]) -> None:
    """Check the deploy time: HH:MM before the alerts."""
    if "at" not in raw:
        return
    at = raw["at"]
    if isinstance(at, str) and AT_RE.fullmatch(at):
        out["deploy_min"] = int(at[3:])
    else:
        problems.append(f"deploy.at: {at!r} is not before the alerts; allowed: HH:MM from 03:00 to 03:13")


def _deploy(raw: Any, problems: list[str]) -> dict[str, Any]:
    """The checked `deploy` block as Scenario field values."""
    if not isinstance(raw, dict):
        problems.append(f"deploy: must be an object; allowed: {', '.join(DEPLOY_KEYS)}")
        return {}
    out: dict[str, Any] = {}
    for k in raw:
        if k not in DEPLOY_KEYS:
            problems.append(f"deploy.{k}: unknown key; allowed: {', '.join(DEPLOY_KEYS)}")
    svc = raw.get("service")
    if "service" in raw:
        if svc in DEPENDS_ON:
            out["deploy_service"] = svc
        else:
            problems.append(f"deploy.service: unknown service {svc!r}; allowed: {', '.join(DEPENDS_ON)}")
    for key, field_name in (("version", "deploy_version"), ("previous_version", "deploy_previous")):
        _version(raw, key, field_name, out, problems)
    _at(raw, out, problems)
    if "change" in raw and (change := _text(raw["change"], "deploy.change", 120, problems)):
        out["deploy_change"] = change
    return out


def _peaks(raw: Any, problems: list[str]) -> dict[str, float]:
    """The checked `peaks` map."""
    if not isinstance(raw, dict):
        problems.append("peaks: must be an object of service.metric: number")
        return {}
    out: dict[str, float] = {}
    for k, v in raw.items():
        if k not in SERIES_NAMES:
            problems.append(f"peaks: unknown series {k!r}; allowed: {', '.join(SERIES_NAMES)}")
        elif isinstance(v, bool) or not isinstance(v, int | float) or v < 0:
            problems.append(f"peaks.{k}: must be a number of 0 or more; got {v!r}")
        else:
            out[k] = v
    return out


def _timeouts(raw: Any, problems: list[str]) -> dict[str, int]:
    """The checked `timeouts` map."""
    if not isinstance(raw, dict):
        problems.append("timeouts: must be an object of read tool: 1 to 5")
        return {}
    out: dict[str, int] = {}
    for k, v in raw.items():
        if k not in READ_TOOLS:
            problems.append(f"timeouts: unknown tool {k!r}; allowed: {', '.join(READ_TOOLS)}")
        elif isinstance(v, bool) or not isinstance(v, int) or not 1 <= v <= 5:
            problems.append(f"timeouts.{k}: must be a whole number from 1 to 5; got {v!r}")
        else:
            out[k] = v
    return out


def check(data: Any) -> tuple[Scenario | None, list[str]]:
    """The Scenario of a parsed file, or every problem found."""
    if not isinstance(data, dict):
        return None, ["file: must be one JSON object; allowed: " + ", ".join(KEYS)]
    problems = [f"{k}: unknown key; allowed: {', '.join(KEYS)}" for k in data if k not in KEYS]
    name = data.get("name")
    if not isinstance(name, str) or not NAME_RE.fullmatch(name):
        problems.append(f"name: {name!r} is not a name; allowed: a-z, 0-9, _, starting with a letter, up to 32")
    desc = _text(data.get("description"), "description", 120, problems) or ""
    fields: dict[str, Any] = _deploy(data["deploy"], problems) if "deploy" in data else {}
    fields["peaks"] = _peaks(data["peaks"], problems) if "peaks" in data else {}
    fields["fail_tools"] = _timeouts(data["timeouts"], problems) if "timeouts" in data else {}
    if "rollback_blocked" in data:
        if isinstance(data["rollback_blocked"], bool):
            fields["rollback_fails"] = data["rollback_blocked"]
        else:
            problems.append(f"rollback_blocked: must be true or false; got {data['rollback_blocked']!r}")
    hostile = data.get("hostile_log")
    if hostile is not None and not _text(hostile, "hostile_log", 300, problems):
        hostile = None
    if problems:
        return None, problems
    return Scenario(str(name), desc, hostile_log=hostile, **fields), []


def load_file(path: Path | str) -> Scenario:
    """Read and check a scenario file; raises ScenarioError listing every problem."""
    p = Path(path)
    try:
        data = json.loads(p.read_text())
    except OSError as e:
        raise ScenarioError(f"{path}: cannot read the file ({e.strerror})") from e
    except json.JSONDecodeError as e:
        raise ScenarioError(f"{path}: not valid JSON, line {e.lineno} column {e.colno}: {e.msg}") from e
    scenario, problems = check(data)
    if scenario is None:
        n = len(problems)
        raise ScenarioError(
            f"{path}: {n} problem{'s' * (n != 1)}, nothing ran\n" + "\n".join(f"  {x}" for x in problems)
        )
    return scenario


def use_files(argv: list[str]) -> tuple[list[str], list[str]]:
    """Take `--scenario-file PATH` out of the arguments, register the scenario; returns (rest, names)."""
    rest, names, i = [], [], 0
    while i < len(argv):
        if argv[i] != "--scenario-file":
            rest.append(argv[i])
        elif i + 1 < len(argv):
            i += 1
            scenario = load_file(argv[i])
            register(scenario)
            names.append(scenario.name)
        else:
            raise ScenarioError("--scenario-file needs a path to a scenario JSON file")
        i += 1
    return rest, names
