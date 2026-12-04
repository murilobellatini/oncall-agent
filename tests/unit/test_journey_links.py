"""Links between chat, report and issue; the issue always exists (AC-JR3, AC-JR4)."""

from incident_agent.journey.build import build_case
from incident_agent.journey.checks import link_problems

from .journey_cases import all_reports, made_up


def test_chat_report_and_issue_link_each_other_and_resolve():
    """AC-JR3: each of the three links the other two, and every link resolves."""
    for name, rep in all_reports().items():
        j = build_case(rep)
        assert link_problems(j) == [], name
        assert 'href="report.html"' in j.files["index.html"] and 'href="issue.html"' in j.files["index.html"]
        assert 'href="issue.html"' in j.files["report.html"] and 'href="index.html"' in j.files["report.html"]
        assert 'href="report.html"' in j.files["issue.html"] and 'href="index.html"' in j.files["issue.html"]


def test_broken_link_is_found():
    """AC-JR3: failure path, a link to a page that does not exist."""
    j = build_case(made_up())
    j.files["report.html"] += '<a href="gone.html">x</a>'
    assert any("gone.html" in p for p in link_problems(j))


def test_issue_is_created_solved_or_not():
    """AC-JR4: FakeGitHub got one issue per run, solved or not; the number is in the report."""
    for rep in (made_up(), made_up(paged=False)):
        j = build_case(rep)
        assert len(j.github.issues) == 1 and f"#{j.issue_no}" in j.files["report.html"]
