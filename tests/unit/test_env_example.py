"""`.env.example` matches the env variables the code reads (SPEC-v0.46.0 E1)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / ".env.example"
CI_ONLY = re.compile(r"GITHUB_.*|GH_TOKEN")
READ = re.compile(r"""os\.(?:environ\.get|environ\.setdefault|getenv|environ)\(?\[?\s*["']([A-Z][A-Z0-9_]*)["']""")


def parse() -> tuple[dict[str, str], list[str]]:
    """Return the name to value map and the raw lines."""
    lines = EXAMPLE.read_text().splitlines()
    pairs = [ln.split("=", 1) for ln in lines if re.match(r"^[A-Z][A-Z0-9_]*=", ln)]
    return dict(pairs), lines


def used_in_code() -> set[str]:
    """Names read from the environment in src, run.py and scripts, minus CI-only ones."""
    files = [*(ROOT / "src").rglob("*.py"), ROOT / "run.py", *(ROOT / "scripts").glob("*.py")]
    names = {n for f in files for n in READ.findall(f.read_text())}
    return {n for n in names if not CI_ONLY.fullmatch(n)}


def test_example_has_key_and_model_with_comments():
    """AC-E1.1: empty key, a model, each with a one-line comment above."""
    values, lines = parse()
    assert values["GEMINI_API_KEY"] == ""
    assert "GEMINI_MODEL" in values
    for name in ("GEMINI_API_KEY", "GEMINI_MODEL"):
        i = next(i for i, ln in enumerate(lines) if ln.startswith(name + "="))
        assert i > 0 and lines[i - 1].startswith("# ") and len(lines[i - 1]) > 2


def test_example_names_exactly_the_used_variables():
    """AC-E1.2: every variable read in code is named, none unused."""
    values, _ = parse()
    assert set(values) - {"GEMINI_API_KEY_2"} == used_in_code()  # the extra keys are read by a loop, not by name


def test_example_has_no_real_looking_value():
    """AC-E1.3: no key-like value, no long random string."""
    values, _ = parse()
    for name, value in values.items():
        if name.endswith(("_KEY", "_TOKEN")):
            assert value == "", name
        assert not re.search(r"AIza|[A-Za-z0-9_\-]{30,}", value), name


def test_gitignore_guide_and_dev_name_the_example():
    """AC-E1.4: .env ignored, .env.example not, guide and dev.sh point to it."""
    ignore = (ROOT / ".gitignore").read_text().splitlines()
    assert ".env" in ignore
    assert not any(ln.strip() in (".env*", ".env.example", "*.example") for ln in ignore)
    assert ".env.example" in (ROOT / "docs" / "run-it-yourself.md").read_text()
    assert ".env.example" in (ROOT / "scripts" / "dev.sh").read_text()
