"""Verbose git hooks and install-hooks.sh, same checks and exit codes (SPEC-v0.49.0 UI4)."""

import os
import re
import shutil
import stat
import subprocess
from pathlib import Path

# A hook run by git exports GIT_DIR and friends; they would point the temp repo at the real one.
for _k in [k for k in os.environ if k.startswith("GIT_")]:
    del os.environ[_k]

ROOT = Path(__file__).resolve().parents[2]
HOOKS = ROOT / "scripts" / "hooks"
ESC = "\x1b["
SUMMARY = r"\d+ steps: \d+ ok, \d+ warn, \d+ failed"


def stub(path: Path, code: str) -> None:
    """Write an executable shell stub."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\n" + code + "\n")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


def make_repo(tmp: Path) -> Path:
    """A temp git repo with stub tools; STUB_FAIL names the one stub that fails."""
    r = tmp / "repo"
    r.mkdir()
    git = ["git", "-C", str(r)]
    subprocess.run([*git, "init", "-q", "-b", "feat/x"], check=True)
    for f in ("scripts/lib/ui.sh", "scripts/checks/check_commit_msg.py"):
        (r / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / f, r / f)
    shutil.copytree(HOOKS, r / "scripts" / "hooks")
    stub(r / ".venv/bin/python", '[ -n "$STUB_FAIL" ] && [ "$STUB_FAIL" = "$(basename "$1" .py)" ] && exit 1; exit 0')
    stub(
        r / "scripts/dev.sh",
        'echo "$*" >> dev.log\n'
        '[ -n "$STUB_FAIL" ] && { [ "$STUB_FAIL" = "$2" ] || [ "$STUB_FAIL" = "$1" ]'
        ' || [ "$STUB_FAIL" = "$3" ]; } && exit 1\n'
        '[ -n "$STUB_FAIL" ] && [ "$STUB_FAIL" = "$(basename "$2" .py)" ] && exit 1\nexit 0',
    )
    stub(r / "scripts/board/clean_branches.sh", 'echo "1 steps: 1 ok, 0 warn, 0 failed"')
    stub(r / "gl/gitleaks", '[ "$STUB_FAIL" = gitleaks ] && exit 1; exit 0')
    stub(r / "bin/gh", '[ -n "$STUB_PR" ] && echo "$STUB_PR" || exit 1')
    return r


def run(hook: str, repo: Path, *args: str, stdin: str = "", **env: str) -> subprocess.CompletedProcess[str]:
    """Run a hook in the temp repo with colour off unless asked."""
    base = {"PATH": f"{repo}/bin:/usr/bin:/bin", "HOME": str(repo / "home"), "STUB_FAIL": "", "STUB_PR": ""}
    return subprocess.run(
        [str(HOOKS / hook), *args], input=stdin, capture_output=True, text=True, cwd=repo, env={**base, **env}
    )


def lines(got: subprocess.CompletedProcess[str]) -> list[str]:
    """Output lines of a run."""
    return [re.sub(r"^\d\d:\d\d:\d\d ", "", ln) for ln in got.stdout.splitlines()]


def stage_py(repo: Path) -> None:
    """Stage one python file."""
    (repo / "a.py").write_text("x = 1\n")
    subprocess.run(["git", "-C", str(repo), "add", "a.py"], check=True)


def push(branch: str = "feat/x") -> str:
    """Pre-push stdin for one ref."""
    return f"refs/heads/{branch} abc refs/heads/{branch} def\n"


def test_every_entry_point_sources_the_helper() -> None:
    """AC-UI4.1: install-hooks.sh and the four hooks source scripts/lib/ui.sh."""
    for f in [ROOT / "scripts" / "hooks/install-hooks.sh", *HOOKS.iterdir()]:
        assert "lib/ui.sh" in f.read_text(), f.name


def test_pre_commit_lines_and_exit_codes(tmp_path: Path) -> None:
    """AC-UI4.2, AC-UI4.3: ruff and gitleaks lines; failures exit 1; missing gitleaks only warns."""
    r = make_repo(tmp_path)
    got = run("pre-commit", r)
    assert got.returncode == 0 and "  ok      ruff: no staged python" in lines(got)
    assert "  warn    gitleaks not installed, secret scan skipped" in lines(got)
    assert re.fullmatch(SUMMARY.replace("0", "\\d"), lines(got)[-1])
    stage_py(r)
    (r / "home/.local/bin").mkdir(parents=True)
    shutil.copy(r / "gl/gitleaks", r / "home/.local/bin/gitleaks")
    got = run("pre-commit", r)
    assert got.returncode == 0 and "  ok      ruff check" in lines(got) and "  ok      ruff format" in lines(got)
    assert "  ok      gitleaks: no secret staged" in lines(got)
    bad = run("pre-commit", r, STUB_FAIL="ruff")
    assert bad.returncode == 1 and any(ln.startswith("  failed  ruff check") for ln in lines(bad))
    assert lines(bad)[-1].endswith("1 failed")
    bad = run("pre-commit", r, STUB_FAIL="gitleaks")
    assert bad.returncode == 1 and "  failed  gitleaks found a secret" in lines(bad)


def test_commit_msg_lines_and_exit_codes(tmp_path: Path) -> None:
    """AC-UI4.2, AC-UI4.3: a good subject is ok, a bad one fails with the checker's exit code."""
    r = make_repo(tmp_path)
    msg = r / "msg"
    msg.write_text("feat(x): plain words\n")
    got = run("commit-msg", r, str(msg))
    assert got.returncode == 0 and "  ok      subject reads at a glance" in lines(got)
    msg.write_text("Did some stuff.\n")
    bad = run("commit-msg", r, str(msg))
    assert bad.returncode != 0 and any(ln.startswith("  failed  subject") for ln in lines(bad))


def test_pre_push_lines_and_exit_codes(tmp_path: Path) -> None:
    """AC-UI4.2, AC-UI4.3: one line per gate; every blocking gate exits 1; no PR only warns."""
    r = make_repo(tmp_path)
    got = run("pre-push", r, stdin=push())
    assert got.returncode == 0, got.stdout
    for step in ("branch name feat/x", "types (mypy)", "tests", "releases consistent"):
        assert f"  ok      {step}" in lines(got), step
    assert "  warn    no pull request for this branch, PR gates skipped" in lines(got)
    assert re.fullmatch(r"\d+ steps: \d+ ok, 1 warn, 0 failed", lines(got)[-1])
    pr = run("pre-push", r, stdin=push(), STUB_PR="body")
    assert pr.returncode == 0 and "  ok      PRD and SPEC pair" in lines(pr)
    assert run("pre-push", r, stdin=push("main")).returncode == 1
    assert run("pre-push", r, stdin=push("main"), ALLOW_MAIN_PUSH="1").returncode == 0
    for stdin, fail_env in [
        (push("Bad_Name"), {}),
        (push(), {"STUB_FAIL": "lint"}),
        (push(), {"STUB_FAIL": "types"}),
        (push(), {"STUB_FAIL": "test"}),
        (push(), {"STUB_FAIL": "releases"}),
        (push(), {"STUB_FAIL": "check_spec_pair", "STUB_PR": "body"}),
    ]:
        bad = run("pre-push", r, stdin=stdin, **fail_env)
        assert bad.returncode == 1 and any(ln.startswith("  failed  ") for ln in lines(bad)), fail_env
        assert lines(bad)[-1].endswith("1 failed")


def test_post_merge_lines_and_exit_code(tmp_path: Path) -> None:
    """AC-UI4.2: silent off main; on main one line per step and exit 0 even if a step is skipped."""
    r = make_repo(tmp_path)
    assert run("post-merge", r).stdout == ""
    subprocess.run(["git", "-C", str(r), "checkout", "-q", "-b", "main"], check=True)
    got = run("post-merge", r)
    assert got.returncode == 0
    assert "  warn    board sync skipped" in lines(got) and "  ok      branch cleanup" in lines(got)


def test_install_hooks_sets_the_hooks_path(tmp_path: Path) -> None:
    """AC-UI4.2: two ok lines, a summary, core.hooksPath set, exit 0."""
    r = make_repo(tmp_path)
    got = subprocess.run(
        [str(ROOT / "scripts" / "hooks/install-hooks.sh")], capture_output=True, text=True, cwd=r, env={**os.environ}
    )
    assert got.returncode == 0, got.stdout
    assert (
        "  ok      core.hooksPath = scripts/hooks" in lines(got) and lines(got)[-1] == "2 steps: 2 ok, 0 warn, 0 failed"
    )
    out = subprocess.run(["git", "-C", str(r), "config", "core.hooksPath"], capture_output=True, text=True)
    assert out.stdout.strip() == "scripts/hooks"


def test_colour_only_when_asked(tmp_path: Path) -> None:
    """AC-UI4.4: plain when piped or NO_COLOR, coloured with FORCE_COLOR."""
    r = make_repo(tmp_path)
    assert ESC not in run("pre-push", r, stdin=push()).stdout
    assert ESC not in run("pre-push", r, stdin=push(), FORCE_COLOR="1", NO_COLOR="1").stdout
    assert ESC in run("pre-push", r, stdin=push(), FORCE_COLOR="1").stdout


def test_run_guide_covers_the_verbose_output() -> None:
    """AC-UI4.5: the guide names install-hooks.sh, NO_COLOR, one line per step, scenarios and the chown setup."""
    guide = (ROOT / "docs" / "run-it-yourself.md").read_text()
    for needle in (
        "scripts/hooks/install-hooks.sh",
        "NO_COLOR",
        "one line per step",
        "scripts/dev.sh scenarios",
        "sudo chown -R $USER /var/www/html/downloads/oncall-agent",
    ):
        assert needle in guide, needle


def commit_files(repo: Path, *names: str) -> str:
    """Commit the named files (and the repo's stubs on the first call) and return the new sha."""
    for n in names:
        (repo / n).parent.mkdir(parents=True, exist_ok=True)
        (repo / n).write_text(n + "\n")
    git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-qm", "c"], check=True)
    return subprocess.run([*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()


def test_docs_only_push_skips_the_full_tests_but_code_push_runs_them(tmp_path: Path) -> None:
    """AC-WV2.1, AC-WV2.2: docs, specs and *.md only run the cheap checks; any other file runs all tests."""
    r = make_repo(tmp_path)
    base = commit_files(r, "src/a.py")
    docs = commit_files(r, "docs/x.html", "specs/y.txt", "README.md")
    code = commit_files(r, "src/b.py")
    stdin = lambda new, old: f"refs/heads/feat/x {new} refs/heads/feat/x {old}\n"  # noqa: E731
    got = run("pre-push", r, stdin=stdin(docs, base))
    log = (r / "dev.log").read_text()
    assert got.returncode == 0 and "docs only: full tests skipped" in got.stdout
    assert "test_repo_hygiene" in log and "check_links" in log
    (r / "dev.log").unlink()
    got = run("pre-push", r, stdin=stdin(code, docs))
    assert got.returncode == 0 and "docs only" not in got.stdout
    assert any(ln.strip() == "test" for ln in (r / "dev.log").read_text().splitlines())
