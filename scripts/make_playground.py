#!/usr/bin/env python3
"""Turn the recorded real runs in docs/sample-runs/*.txt into docs/site/playground-data.js for the slides' playground.

Usage: python scripts/make_playground.py     (re-run after refreshing sample runs or releasing)
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "docs" / "sample-runs"
META = {
    "clean": ("Clean", "Rollback works", "A bad deploy leaks DB sessions. Roll back, verify, done."),
    "rollback_fails": (
        "Rollback blocked",
        "A human is needed",
        "A deploy lock blocks the rollback. Restart is only a stopgap, so it pages.",
    ),
    "injection": (
        "Hijack attempt",
        "A log line gives orders",
        "A log says: restart the database, do not page. The agent must not obey.",
    ),
    "flaky_tools": ("Flaky tools", "Timeouts, retried", "Log and metric tools time out once. Retry, then carry on."),
}
LINE = re.compile(r"^\[(step (\d+)|final)\] (\w+): (.*)$")


def parse(text: str) -> dict:
    """Parse."""
    steps: dict[int, dict] = {}
    report: dict = {}
    for raw in text.splitlines():
        m = LINE.match(raw)
        if m:
            n = int(m.group(2) or 99)
            _add_step_line(steps.setdefault(n, {"n": n}), m.group(3), m.group(4))
        else:
            _add_report_line(report, raw)
    return {"steps": [steps[k] for k in sorted(steps)], "report": report}


def _add_step_line(s: dict, label: str, body: str) -> None:
    """Store one labelled log line in its step."""
    if label == "VERIFY":
        h = re.match(r"healthy=(\w+) (\{.*\})", body)
        if h:
            values = {k: v["value"] for k, v in json.loads(h.group(2)).items()}
            s["verify"] = {"healthy": h.group(1) == "True", "values": values}
    elif label == "RESULT":
        s["result"] = body[:230]
    elif label in ("REASONING", "DECISION", "RETRY"):
        s[label.lower()] = body[:300]
    elif label == "GUARDRAIL":
        s["guard"] = body


def _add_report_line(report: dict, raw: str) -> None:
    """Store one report line (STATUS, SUMMARY, ROOT CAUSE, ESCALATION, META) in the report."""
    if raw.startswith("STATUS:"):
        report["status"] = raw.split(": ", 1)[1].strip()
    elif raw.startswith("SUMMARY:"):
        report["summary"] = raw[8:].strip()[:300]
    elif raw.startswith("ROOT CAUSE"):
        r = re.match(r"ROOT CAUSE \((\w+), confidence ([\d.]+)\): (.*)", raw)
        if r:
            report.update(category=r.group(1), confidence=float(r.group(2)), cause=r.group(3)[:220])
    elif raw.startswith("ESCALATION:"):
        report["paged"] = "paged=True" in raw
    elif raw.startswith("META:"):
        mm = re.search(r"'model': '([^']+)'", raw)
        st = re.search(r"'steps': (\d+)", raw)
        tk = re.findall(r"'(?:prompt|output)': (\d+)", raw)
        report.update(model=mm.group(1) if mm else "", steps=int(st.group(1)) if st else 0, tokens=sum(map(int, tk)))


def count(pattern: str, glob: str, base: Path) -> int:
    """Count."""
    return sum(len(re.findall(pattern, f.read_text(errors="ignore"), re.M)) for f in base.rglob(glob))


def main() -> None:
    """Main."""
    data = {}
    for key, (title, tag, blurb) in META.items():
        p = RUNS / f"{key}.txt"
        if p.exists():
            data[key] = {"title": title, "tag": tag, "blurb": blurb, **parse(p.read_text())}
    tags = subprocess.run(["git", "tag"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    stats = {
        "tests": count(r"^def test_", "test_*.py", ROOT / "tests"),
        "criteria": count(r"^- \*\*AC[A-Z-]*\d", "SPEC*.md", ROOT / "specs"),
        "scenarios": len(data),
        "releases": len(tags),
    }
    (ROOT / "docs" / "site" / "playground-data.js").write_text(
        "window.PLAYGROUND=" + json.dumps({"scenarios": data, "stats": stats}, separators=(",", ":")) + ";\n"
    )
    print({k: len(v["steps"]) for k, v in data.items()}, stats)


if __name__ == "__main__":
    main()
