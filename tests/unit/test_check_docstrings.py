"""The docstring check must fail on a missing docstring and pass on a documented file (no network)."""

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "check_docstrings", Path(__file__).parents[2] / "scripts" / "checks/check_code.py"
)
assert spec and spec.loader
check_docstrings = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_docstrings)


def test_missing_docstrings_are_listed_with_line() -> None:
    """A function, a method, a dunder and a class without docstring are all reported."""
    source = (
        "class A:\n    def __init__(self):\n        pass\n\n"
        "    async def _b(self):\n        pass\n\ndef f():\n    pass\n"
    )
    found = check_docstrings.missing_in_source(source, "x.py")
    assert found == [
        "x.py:1: ClassDef A",
        "x.py:2: FunctionDef __init__",
        "x.py:5: AsyncFunctionDef _b",
        "x.py:8: FunctionDef f",
    ]


def test_documented_file_passes() -> None:
    """A file where everything has a docstring reports nothing."""
    source = 'class A:\n    """Doc."""\n\n    def f(self):\n        """Doc."""\n'
    assert check_docstrings.missing_in_source(source, "x.py") == []


def test_main_exit_codes(tmp_path: Path) -> None:
    """The command fails on a bad file and succeeds on a good one."""
    bad, good = tmp_path / "bad.py", tmp_path / "good.py"
    bad.write_text("def f():\n    pass\n")
    good.write_text('def f():\n    """Doc."""\n')
    assert check_docstrings.docstrings_main([str(bad)]) == 1
    assert check_docstrings.docstrings_main([str(good)]) == 0
