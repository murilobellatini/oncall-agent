"""The merge queue workflow runs safely: one at a time, right triggers, board token (AC-Q4.1)."""

import re
from pathlib import Path

FLOW = Path(__file__).parents[2] / ".github" / "workflows" / "merge-queue.yml"


def test_workflow_triggers_lock_and_token() -> None:
    """It runs on CI success, a timer and by hand, one run at a time, with BOARD_TOKEN."""
    text = FLOW.read_text()
    for trigger in ("workflow_run:", "schedule:", "workflow_dispatch:"):
        assert trigger in text
    assert "group: merge-queue" in text
    assert re.search(r"cancel-in-progress:\s*false", text)
    assert "secrets.BOARD_TOKEN" in text and "scripts/merge_queue.py" in text
