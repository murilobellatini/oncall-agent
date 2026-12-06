"""The verbose log of one run: input, every tool call with its return, every request sent to the model.

Only `run.py` builds these (unless `--verbosity quiet`); every other caller of `Agent` stays lean. The log holds no key:
the model client adds the key and URL itself, and a scrub removes any key value before the file is written.
"""

from __future__ import annotations

import json
import os
import re
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from incident_agent.core.agent import Agent
from incident_agent.core.prompts import SYSTEM, brief
from incident_agent.sim.world import World
from incident_agent.tools.registry import TOOLS

VERBOSE_VERSION = 1
MAX_CHARS = 20_000
KEY_TOKEN = re.compile(r"AIza[\w-]{10,}")
KEY_VARS = ("GEMINI_API_KEY", *(f"GEMINI_API_KEY_{i}" for i in range(2, 10)))


def cut(value: Any) -> Any:
    """Copy a JSON-like value, cutting any string over MAX_CHARS with a marker that says how much was left out."""
    if isinstance(value, str):
        extra = len(value) - MAX_CHARS
        return value if extra <= 0 else f"{value[:MAX_CHARS]}... [cut, {extra} more characters]"
    if isinstance(value, dict):
        return {str(k): cut(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [cut(v) for v in value]
    if value is None or isinstance(value, bool | int | float):
        return value
    return cut(str(value))


def scrub(text: str) -> str:
    """Replace every key value of the environment and every `AIza...` token with [redacted]."""
    secrets = {os.environ.get(n, "").strip() for n in KEY_VARS} - {""}
    for secret in sorted(secrets, key=len, reverse=True):
        text = text.replace(secret, "[redacted]")
    return KEY_TOKEN.sub("[redacted]", text)


class Recorder:
    """Collects the three parts of the verbose log."""

    def __init__(self, scenario: str, params: dict[str, Any], world: World) -> None:
        """Start the log with the input: scenario, params, system instructions, first data and tool names."""
        self.input = cut(
            {
                "scenario": scenario,
                "params": params,
                "system": SYSTEM,
                "first_data": brief(world),
                "tools": sorted(TOOLS),
            }
        )
        self.tool_calls: list[Any] = []
        self.requests: list[Any] = []
        self.seen = 0  # messages of the history already stored

    def to_dict(self) -> dict[str, Any]:
        """The log as it is saved."""
        return {
            "verbose_version": VERBOSE_VERSION,
            "input": self.input,
            "tool_calls": self.tool_calls,
            "requests": self.requests,
        }

    def write(self, path: Path) -> None:
        """Save the log, with every key removed."""
        path.write_text(scrub(json.dumps(self.to_dict(), indent=2, default=str)) + "\n")


class RecordingLLM:
    """Wraps a model client and notes what each step sends and gets back; everything else is passed through."""

    def __init__(self, llm: Any, rec: Recorder, echo: Callable[[str], None] | None = None) -> None:
        """Wrap `llm`, noting into `rec`; with `echo`, also print each request and response live (no key)."""
        self.llm, self.rec, self.echo = llm, rec, echo

    def __getattr__(self, name: str) -> Any:
        """Anything but `generate` is the wrapped client's (model, timeout)."""
        return getattr(self.llm, name)

    def generate(self, system: str, history: list[Any], decls: list[Any], only: list[str] | None = None) -> Any:
        """Ask the model, and store the request: the full first one, then only the messages added since."""
        n = len(self.rec.requests) + 1
        if self.echo:
            req = {"system": system, "history": history, "tools": [d.get("name") for d in decls], "only": only}
            self.echo(f"--- model call {n}: request ---\n" + scrub(json.dumps(cut(req), indent=2, default=str)))
        resp = self.llm.generate(system, history, decls, only)
        if self.echo:
            out = {"content": resp.content, "usage": dict(resp.usage)}
            self.echo(f"--- model call {n}: response ---\n" + scrub(json.dumps(cut(out), indent=2, default=str)))
        rec = self.rec
        rec.requests.append(
            {
                "step": len(rec.requests) + 1,
                "system": cut(system),
                "history": cut(history[rec.seen :]),
                "history_from": rec.seen,
                "tools": [d.get("name") for d in decls],
                "only": only,
                "usage": dict(resp.usage),
            }
        )
        rec.seen = len(history)
        return resp


class RecordingAgent(Agent):
    """The agent, noting every tool call with its return into the recorder."""

    recorder: Recorder

    def _call(self, step: int, name: str, args: dict[str, Any]) -> Any:
        """Run the tool as usual and store the call, with its return or its error."""
        t0 = time.monotonic()
        entry: dict[str, Any] = {"step": step, "name": name, "args": cut(args)}
        try:
            result = super()._call(step, name, args)
        except Exception as e:
            entry |= {"error": str(e), "seconds": round(time.monotonic() - t0, 2)}
            self.recorder.tool_calls.append(entry)
            raise
        entry |= {"return": cut(result), "seconds": round(time.monotonic() - t0, 2)}
        self.recorder.tool_calls.append(entry)
        return result
