"""The merge queue workflow runs safely: one at a time, right triggers, board token (AC-Q4.1)."""

import re
from pathlib import Path

FLOW = Path(__file__).parents[2] / ".github" / "workflows" / "merge-queue.yml"


def test_workflow_triggers_lock_and_token() -> None:
    """AC-K3.3: by hand only, one run at a time, with BOARD_TOKEN; ci.yml runs the queue and the tag step."""
    text = FLOW.read_text()
    assert "workflow_dispatch:" in text
    for trigger in ("workflow_run:", "schedule:"):
        assert trigger not in text
    assert "group: merge-queue" in text
    assert re.search(r"cancel-in-progress:\s*false", text)
    assert "secrets.BOARD_TOKEN" in text and "scripts/board/merge_queue.py" in text
    ci = (FLOW.parent / "ci.yml").read_text()
    assert "scripts/board/merge_queue.py" in ci and "scripts/ci/releases.py tag --apply" in ci
