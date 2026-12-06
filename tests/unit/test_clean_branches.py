"""Clean merged branches and their worktrees, with a stub gh (SPEC-v0.78.0 CW1)."""

import os
import re
import shutil
import stat
import subprocess
from pathlib import Path

for _k in [k for k in os.environ if k.startswith("GIT_")]:
    del os.environ[_k]

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "board" / "clean_branches.sh"
ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def git(repo: Path, *args: str) -> str:
    """Run git in a repo and return its output."""
    out = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True, env={**os.environ, **ENV}
    )
    return out.stdout.strip()


def make_repo(tmp: Path) -> Path:
    """A repo on main with a remote and a stub gh; tmp/prs/<branch> holds the PR state."""
    origin = tmp / "origin.git"
    subprocess.run(["git", "init", "-q", "--bare", str(origin)], check=True)
    repo = tmp / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    (repo / "scripts/board").mkdir(parents=True)
    (repo / "scripts/lib").mkdir()
    shutil.copy(SCRIPT, repo / "scripts/board/clean_branches.sh")
    shutil.copy(ROOT / "scripts/lib/ui.sh", repo / "scripts/lib/ui.sh")
    (repo / "f").write_text("a")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "init")
    git(repo, "remote", "add", "origin", str(origin))
    git(repo, "push", "-q", "origin", "main")
    gh = tmp / "bin/gh"
    gh.parent.mkdir()
    gh.write_text('#!/bin/sh\nf="$STUB_PR_DIR/$(echo "$4" | tr / _)"\n[ -f "$f" ] && cat "$f" || echo NONE\n')
    gh.chmod(gh.stat().st_mode | stat.S_IEXEC)
    (tmp / "prs").mkdir()
    return repo


def branch(repo: Path, tmp: Path, name: str, state: str | None, dirty: bool = False, merge: bool = True) -> Path:
    """Create a branch with one commit and a worktree; merge it into main unless told not to."""
    wt = tmp / "wt" / name.replace("/", "_")
    git(repo, "worktree", "add", "-q", "-b", name, str(wt))
    (wt / f"{name.replace('/', '_')}.txt").write_text("x")
    git(wt, "add", "-A")
    git(wt, "commit", "-qm", name)
    if merge:
        git(repo, "merge", "-q", "--no-edit", name)
    if dirty:
        (wt / "f").write_text("changed")
    if state:
        (tmp / "prs" / name.replace("/", "_")).write_text(state)
    return wt


def clean(repo: Path, tmp: Path, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
    """Run the script from the repo root with the stub gh first on PATH."""
    e = {"PATH": f"{tmp}/bin:/usr/bin:/bin", "HOME": str(tmp), "STUB_PR_DIR": str(tmp / "prs"), **ENV, **env}
    return subprocess.run(
        [str(repo / "scripts/board/clean_branches.sh"), *args], capture_output=True, text=True, cwd=repo, env=e
    )


def branches(repo: Path) -> list[str]:
    """Local branch names."""
    return git(repo, "branch", "--format=%(refname:short)").split()


def test_merged(tmp_path: Path) -> None:
    """AC-CW1.1: merged PR, clean worktree: worktree removed, then branch deleted."""
    repo = make_repo(tmp_path)
    wt = branch(repo, tmp_path, "feat/done", "MERGED")
    got = clean(repo, tmp_path)
    assert got.returncode == 0, got.stdout + got.stderr
    assert not wt.exists()
    assert "feat/done" not in branches(repo)
    assert "feat/done" not in git(repo, "worktree", "list")


def test_closed(tmp_path: Path) -> None:
    """AC-CW1.2: a closed PR is treated like a merged one."""
    repo = make_repo(tmp_path)
    wt = branch(repo, tmp_path, "fix/gone", "CLOSED")
    clean(repo, tmp_path)
    assert not wt.exists()
    assert "fix/gone" not in branches(repo)


def test_open_kept(tmp_path: Path) -> None:
    """AC-CW1.3: an open PR keeps branch and worktree."""
    repo = make_repo(tmp_path)
    wt = branch(repo, tmp_path, "feat/wip", "OPEN", merge=False)
    got = clean(repo, tmp_path)
    assert wt.exists()
    assert "feat/wip" in branches(repo)
    assert "feat/wip" in got.stdout


def test_dirty_kept(tmp_path: Path) -> None:
    """AC-CW1.4: a merged branch with uncommitted changes stays, with a warning naming it."""
    repo = make_repo(tmp_path)
    wt = branch(repo, tmp_path, "feat/dirty", "MERGED", dirty=True)
    got = clean(repo, tmp_path)
    assert wt.exists()
    assert "feat/dirty" in branches(repo)
    assert re.search(r"warn\s+feat/dirty.*uncommitted", got.stdout)


def test_no_pr_kept(tmp_path: Path) -> None:
    """AC-CW1.5: a branch without a PR keeps branch and worktree."""
    repo = make_repo(tmp_path)
    wt = branch(repo, tmp_path, "feat/nopr", None, merge=False)
    clean(repo, tmp_path)
    assert wt.exists()
    assert "feat/nopr" in branches(repo)


def test_never_force(tmp_path: Path) -> None:
    """AC-CW1.6: a refusal by git is a warning, nothing is forced, and the script has no force flags."""
    repo = make_repo(tmp_path)
    branch(repo, tmp_path, "feat/extra", "MERGED", merge=False)
    got = clean(repo, tmp_path)
    assert "feat/extra" in branches(repo)
    assert re.search(r"warn\s+feat/extra.*refused", got.stdout)
    text = SCRIPT.read_text()
    assert "--force" not in text
    assert not re.search(r"branch -D|worktree remove -f", text)


def test_output(tmp_path: Path) -> None:
    """AC-CW1.7: each branch prints a timed, coloured line with action and reason."""
    repo = make_repo(tmp_path)
    branch(repo, tmp_path, "feat/a", "MERGED")
    branch(repo, tmp_path, "feat/b", "OPEN", merge=False)
    got = clean(repo, tmp_path, FORCE_COLOR="1")
    assert "\x1b[" in got.stdout
    assert re.search(r"\d\d:\d\d:\d\d .*feat/a: deleted \(MERGED\)", got.stdout)
    assert re.search(r"\d\d:\d\d:\d\d .*feat/b: kept \(OPEN\)", got.stdout)
    assert re.search(r"\d+ steps: \d+ ok, \d+ warn, \d+ failed", got.stdout)


def test_dry_run(tmp_path: Path) -> None:
    """A dry run changes nothing."""
    repo = make_repo(tmp_path)
    wt = branch(repo, tmp_path, "feat/d", "MERGED")
    got = clean(repo, tmp_path, "--dry-run")
    assert wt.exists()
    assert "feat/d" in branches(repo)
    assert "would" in got.stdout
