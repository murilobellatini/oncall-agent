"""Pieces every journey page shares: the assets of the mock, icons, escaping, the stepper and the footer line."""

from __future__ import annotations

from html import escape
from pathlib import Path

ASSETS = Path(__file__).parent / "assets"
PAGES = {"chat": "index.html", "report": "report.html", "issue": "issue.html", "mail": "notify.html"}
STEPS = (("chat", "Alert in channel"), ("report", "Report"), ("issue", "Follow-up issue"), ("mail", "Page and email"))


def asset(name: str) -> str:
    """Text of a file in `assets/`."""
    return (ASSETS / name).read_text()


def esc(x: object) -> str:
    """HTML-escape any value."""
    return escape(str(x))


def ic(name: str) -> str:
    """An inline icon from the sprite."""
    return f'<svg class="i"><use href="#{name}"/></svg>'


def sev_class(severity: str) -> str:
    """The CSS class of a severity word."""
    return "sv-" + severity.lower() if severity else ""


def stepper(current: str) -> str:
    """The journey navigation of the mock: four steps, each a link to a sibling page."""
    links = "".join(
        f'<a href="{PAGES[k]}"{" class=on aria-current=step" if k == current else ""}><b>{i}</b>{label}</a>'
        for i, (k, label) in enumerate(STEPS, 1)
    )
    n = [k for k, _ in STEPS].index(current) + 1
    return f'<nav class="stepper" aria-label="Journey"><span class="lbl">Step {n} of 4</span>{links}</nav>'


def foot(meta: dict[str, object], extra: str = "") -> str:
    """The one footer line (AC-JA8): what is simulated and what is real."""
    real = "The model is a script (offline run)." if meta.get("model") == "offline-script" else "LLM calls are real."
    simulated = "Simulated environment: tools, chat, issue, page and mail are stubs."
    return f'<p class="sfoot">{simulated} {real}{" " + esc(extra) if extra else ""}</p>'


def document(title: str, css: str, body: str, script: str = "") -> str:
    """One standalone page: no network, styles and sprite inline."""
    return (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{esc(title)}</title><style>{css}\n{asset('variant.css')}</style></head>"
        f"<body>{asset('sprite.svg')}{body}{script}</body></html>\n"
    )
