"""Chat message and its stub (AC-JC1, AC-JC2)."""

from incident_agent.journey.build import build_case

from .journey_cases import all_reports, made_up


def test_one_post_per_message_then_edits():
    """AC-JC1: the alert is posted, the agent message is posted once and edited at each step, never reposted."""
    j = build_case(made_up())
    texts = [p["text"] for p in j.slack.posts]
    assert texts[0].startswith("FIRING") and sum(t.startswith("Investigating") for t in texts) == 1
    assert j.slack.edits and all(i == 1 for i, _ in j.slack.edits)
    assert j.slack.edits[-1][1].startswith("Investigating")


def test_final_message_has_the_outcome_and_the_buttons():
    """AC-JC2: fixed or not, root cause, who is paged, do this now, and report, issue and page buttons."""
    html = build_case(made_up()).files["index.html"]
    final = html.split('id="m3"')[1]
    for part in (
        "NOT FIXED",
        "ledger-api",
        "ledger-oncall, PD-1",
        "Raise the queue limit now.",
        "Open report",
        "View issue",
        "Page details",
    ):
        assert part in final, part
    ok = build_case(made_up(paged=False)).files["index.html"].split('id="m3"')[1]
    assert "FIXED · RESOLVED" in ok and "Page details" not in ok


def test_every_case_has_a_chat_page():
    """AC-JC1: every case renders the channel with the steps as a checklist."""
    for name, rep in all_reports().items():
        assert 'class="chk"' in build_case(rep).files["index.html"], name
