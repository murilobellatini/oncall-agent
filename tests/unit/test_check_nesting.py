"""The nesting check must fail on deep functions and pass on flat ones (no network)."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).parents[2]
spec = importlib.util.spec_from_file_location("check_nesting", ROOT / "scripts" / "checks/check_code.py")
assert spec and spec.loader
check_nesting = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_nesting)

DEEP = (
    "def f(x):\n    try:\n        if x:\n            for i in x:\n                print(i)\n"
    "    except OSError:\n        pass\n"
)


def test_depth_three_fails_with_message() -> None:
    """A for inside an if inside a try is reported with file, line, name and the fix."""
    assert check_nesting.over_limit(DEEP, "x.py") == ["x.py:1: f depth 3, limit 2, extract a named method"]


def test_depth_two_passes() -> None:
    """Two stacked blocks are within the limit."""
    src = "def f(x):\n    if x:\n        for i in x:\n            pass\n"
    assert check_nesting.over_limit(src, "x.py") == []


def test_elif_else_count_as_one_level() -> None:
    """Branches of one if chain stay at the level of the if."""
    src = (
        "def f(x):\n    if x:\n        pass\n    elif x > 1:\n        for i in x:\n            pass\n"
        "    else:\n        pass\n"
    )
    assert check_nesting.over_limit(src, "x.py") == []


def test_nested_function_measured_on_its_own() -> None:
    """An inner function does not add to the outer depth."""
    src = "def f(x):\n    if x:\n        def g(y):\n            for i in y:\n                pass\n"
    assert check_nesting.over_limit(src, "x.py") == []


def test_try_with_while_match_each_count() -> None:
    """Each of try, with, while and match is one level."""
    src = (
        "def f(x):\n    try:\n        with x:\n            while x:\n                pass\n    finally:\n        pass\n"
    )
    assert len(check_nesting.over_limit(src, "x.py")) == 1
    src = (
        "def g(x):\n    match x:\n        case 1:\n"
        "            if x:\n                for i in x:\n                    pass"
    )
    assert len(check_nesting.over_limit(src, "x.py")) == 1


def test_main_exit_codes(tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    """The command fails on a deep file with a summary line and passes on a flat one."""
    bad, good = tmp_path / "bad.py", tmp_path / "good.py"
    bad.write_text(DEEP)
    good.write_text("def f():\n    pass\n")
    assert check_nesting.nesting_main([str(bad)]) == 1
    assert capsys.readouterr().out.splitlines()[-1] == "nesting: failed, 1 over the limit"
    assert check_nesting.nesting_main([str(good)]) == 0
    assert capsys.readouterr().out.splitlines()[-1].startswith("nesting: ok")


def test_wired_in_ci_and_pre_push() -> None:
    """dev.sh runs the script; CI and the pre-push hook call dev.sh check lint."""
    assert "scripts/checks/check_code.py nesting" in (ROOT / "scripts/dev.sh").read_text()
    assert "dev.sh check lint" in (ROOT / ".github/workflows/ci.yml").read_text()
    assert "dev.sh check lint" in (ROOT / "scripts/hooks/pre-push").read_text()


def test_repo_has_no_offender(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """The real code is within the limit, with no exception list."""
    monkeypatch.chdir(ROOT)
    assert check_nesting.nesting_main([]) == 0
