"""Model fields on cards: parse the Models line, plan the edits, create the fields (fakes only, no network)."""

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("set_models", ROOT / "scripts" / "board/set_models.py")
assert spec and spec.loader
set_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(set_models)


def test_parse_reads_the_models_line() -> None:
    """The line `Models: spec X, build Y` gives the two models, whatever the case, with a note after it."""
    body = "Lead.\n\nModels: spec Opus, build sonnet (contract change).\n"
    assert set_models.parse_models(body) == ("Opus", "Sonnet")


def test_parse_allows_notes_between_the_models() -> None:
    """Notes in brackets or after a comma between the two models do not hide the build model."""
    assert set_models.parse_models("Models: spec Sonnet (done), build Sonnet (mock on Haiku)") == ("Sonnet", "Sonnet")
    assert set_models.parse_models("Models: spec Opus, max 3 loops (new design), build Sonnet") == ("Opus", "Sonnet")


def test_parse_rejects_missing_or_unknown() -> None:
    """No line, or a model outside Haiku, Sonnet, Opus, gives None."""
    assert set_models.parse_models("no line here") is None
    assert set_models.parse_models("Models: spec GPT, build Sonnet") is None
    assert set_models.parse_models("") is None


def test_plan_sets_only_what_differs() -> None:
    """Idempotent: a card that already holds the values gets no edit; a changed one gets only that field."""
    issues = [
        {"number": 1, "body": "Models: spec Sonnet, build Haiku"},
        {"number": 2, "body": "Models: spec Opus, build Opus"},
    ]
    current = {1: {"Spec model": "Sonnet", "Build model": "Haiku"}, 2: {"Spec model": "Sonnet"}}
    edits = set_models.plan(issues, current)
    assert edits == [(2, "Spec model", "Opus"), (2, "Build model", "Opus")]
    assert set_models.plan(issues, {1: current[1], 2: {"Spec model": "Opus", "Build model": "Opus"}}) == []


def test_plan_skips_cards_without_line_and_off_board() -> None:
    """A card with no Models line, or not on the board, is reported as skipped, never edited."""
    issues = [{"number": 3, "body": "nothing"}, {"number": 4, "body": "Models: spec Haiku, build Haiku"}]
    assert set_models.plan(issues, {3: {}}) == []
    assert set_models.missing_lines(issues) == [3]


class FakeGh:
    """A gh stand-in that records every call and answers field-list from a dict."""

    def __init__(self, fields: list[str]) -> None:
        """Start with the named single-select fields already on the board."""
        self.fields = list(fields)
        self.calls: list[tuple[str, ...]] = []

    def __call__(self, *args: str) -> str:
        """Record the call; field-list answers with the fields, field-create adds one."""
        self.calls.append(args)
        if args[1] == "field-create":
            self.fields.append(args[args.index("--name") + 1])
        if args[1] == "field-list":
            items = [
                {"name": n, "id": f"id-{n}", "options": [{"name": m, "id": f"o-{m}"} for m in set_models.MODELS]}
                for n in self.fields
            ]
            return json.dumps({"fields": items})
        return ""


def test_ensure_fields_creates_only_missing() -> None:
    """Both fields are created with the three options when absent, and nothing is created when present."""
    gh = FakeGh(["Spec model"])
    fields = set_models.ensure_fields(gh)
    creates = [c for c in gh.calls if c[1] == "field-create"]
    assert len(creates) == 1 and "Build model" in creates[0]
    assert "Haiku,Sonnet,Opus" in creates[0]
    assert set(fields) == {"Spec model", "Build model"}
    again = FakeGh(["Spec model", "Build model"])
    set_models.ensure_fields(again)
    assert not [c for c in again.calls if c[1] == "field-create"]


def test_dry_run_writes_nothing() -> None:
    """With dry_run, apply prints the edits and calls no gh edit."""
    gh = FakeGh(["Spec model", "Build model"])
    fields = set_models.ensure_fields(gh)
    out = set_models.apply([(2, "Spec model", "Opus")], fields, {2: "item"}, "proj", gh, dry_run=True)
    assert out == ["#2 Spec model -> Opus"]
    assert not [c for c in gh.calls if c[1] == "item-edit"]


def test_skills_and_docs_carry_the_fields() -> None:
    """The skills issue, board and pick-model name the fields and the model parameter; the guide has the block."""
    skills = ROOT / ".claude" / "skills"
    for name in ("issue", "board", "pick-model"):
        assert "Build model" in (skills / name / "SKILL.md").read_text(), name
    assert "`model` parameter" in (skills / "board" / "SKILL.md").read_text()
    assert "Models: spec" in (skills / "issue" / "SKILL.md").read_text()
    assert "scripts/board/set_models.py" in (ROOT / "docs" / "run-it-yourself.md").read_text()
    assert "scripts/board/set_models.py" in (ROOT / "docs" / "skills.md").read_text()
    assert len((ROOT / "CONSTITUTION.md").read_text().split()) <= 900
