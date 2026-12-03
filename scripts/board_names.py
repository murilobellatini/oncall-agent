"""Single source for the board name and column names (the constitution says what they mean)."""

from __future__ import annotations

BOARD = "OnCall Agent Delivery Tracker"
BACKLOG = "Backlog"
SPECIFICATION = "Specification"
SPEC_REVIEW = "Spec Review"
IN_DEVELOPMENT = "In Development"
ACCEPTANCE = "Acceptance"
DONE = "Done"

COLUMNS = (BACKLOG, SPECIFICATION, SPEC_REVIEW, IN_DEVELOPMENT, ACCEPTANCE, DONE)
OWNER_TURN = frozenset({BACKLOG, SPEC_REVIEW, ACCEPTANCE})
AGENT_TURN = frozenset({SPECIFICATION, IN_DEVELOPMENT})

# Board colour and description per column: who acts, and the gate that moves a card in.
COLUMN_STYLE = {
    BACKLOG: ("BLUE", "Owner: drop ideas and requirements."),
    SPECIFICATION: ("ORANGE", "Agent: drafts spec and PRD. Gate 0 (owner): requirements are correct, start."),
    SPEC_REVIEW: ("BLUE", "Owner: reviews spec and PRD. The agent moves the card here when the draft is ready."),
    IN_DEVELOPMENT: ("ORANGE", "Agent: builds, tests, merges on green. Gate 1 (owner): spec approved."),
    ACCEPTANCE: (
        "BLUE",
        "Owner: accepts, or sends back to In Development. The agent moves the card here after the merge.",
    ),
    DONE: ("GRAY", "Gate 2 (owner): accepted and closed."),
}
