"""Readable shell scripts: one shared output helper, verbose steps, sudo-free publish (SPEC-v0.44.0 UI1, UI2)."""

import os
import re
import stat
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / "scripts" / "lib" / "ui.sh"
SCRIPTS = ("dev.sh", "board/clean_branches.sh", "ci/publish_pi.sh")
ESC = "\x1b["
DEST = "/var/www/html/downloads/oncall-agent"


STAMP = re.compile(r"^\d\d:\d\d:\d\d ")


def plain(text: str) -> list[str]:
    """Output lines without the time prefix."""
    return [STAMP.sub("", ln) for ln in text.splitlines()]


def sh(code: str, **env: str) -> subprocess.CompletedProcess[str]:
    """Source the helper and run the given shell code."""
    clean = {k: v for k, v in os.environ.items() if k not in ("NO_COLOR", "FORCE_COLOR")}
    return subprocess.run(
        ["bash", "-c", f". {UI}; {code}"], capture_output=True, text=True, env={**clean, **env}, cwd=ROOT
    )


def run_script(name: str, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
    """Run one script from the repo, colour off unless asked."""
    clean = {k: v for k, v in os.environ.items() if k not in ("NO_COLOR", "FORCE_COLOR")}
    return subprocess.run(
        [str(ROOT / "scripts" / name), *args], capture_output=True, text=True, env={**clean, **env}, cwd=ROOT
    )


def fake_bin(tmp: Path) -> str:
    """A PATH with a fake gh and git so a dry run needs no network and no repo state."""
    b = tmp / "bin"
    b.mkdir()
    (b / "gh").write_text('#!/bin/sh\ncase "$*" in *feat*) echo OPEN;; *spec*) echo NONE;; *) echo MERGED;; esac\n')
    (b / "git").write_text(
        "#!/bin/sh\n"
        'case "$1" in\n'
        "  for-each-ref) printf 'main\\nfeat/x\\ndocs/old\\ndocs/spec-y\\ncur\\n';;\n"
        '  branch) [ "$2" = --show-current ] && echo cur;;\n'
        "  rev-parse) echo " + str(ROOT) + ";;\n"
        "esac\n"
    )
    for f in b.iterdir():
        f.chmod(f.stat().st_mode | stat.S_IEXEC)
    return f"{b}:{os.environ['PATH']}"


def test_helper_defines_the_five_functions_in_40_lines() -> None:
    """AC-UI1.1: step, ok, warn, fail, summary; at most 40 lines; plain shell."""
    assert len(UI.read_text().splitlines()) <= 40
    for fn in ("step", "ok", "warn", "fail", "summary"):
        assert sh(f"type -t {fn}").stdout.strip() == "function", fn
    assert UI.read_text().startswith("#")  # no shebang tricks, no external tools
    assert "gum" not in UI.read_text()


def test_three_scripts_source_the_helper() -> None:
    """AC-UI1.2: each script sources scripts/lib/ui.sh."""
    for name in SCRIPTS:
        assert "lib/ui.sh" in (ROOT / "scripts" / name).read_text(), name


def test_gum_is_not_a_requirement_or_called() -> None:
    """AC-UI1.3: no gum in requirements or scripts."""
    for f in ("requirements.txt", "requirements-dev.txt"):
        assert "gum" not in (ROOT / f).read_text().lower(), f
    for name in SCRIPTS:
        assert not re.search(r"\bgum\b", (ROOT / "scripts" / name).read_text()), name


def test_dry_runs_print_one_line_per_step_and_a_summary(tmp_path: Path) -> None:
    """AC-UI2.1: dev check, clean branches and publish dry runs end ok with a summary line."""
    path = fake_bin(tmp_path)
    outs = [
        run_script("dev.sh", "check", DEV_DRY="1"),
        run_script("board/clean_branches.sh", "--dry-run", PATH=path),
        run_script("ci/publish_pi.sh", "--dry-run"),
    ]
    for got in outs:
        lines = plain(got.stdout)
        assert got.returncode == 0, got.stderr
        assert re.fullmatch(r"\d+ steps: \d+ ok, \d+ warn, 0 failed", lines[-1]), lines[-1]
        assert any(re.match(r"  ok +\S", ln) for ln in lines)
    assert "warn" in outs[1].stdout and "would delete" in outs[1].stdout


def test_a_failed_step_is_counted_and_exits_non_zero() -> None:
    """AC-UI2.2: failed line, counted in the summary, exit code 1."""
    got = sh("ok one; fail two; summary")
    assert got.returncode == 1
    assert "  failed  two" in got.stdout and plain(got.stdout)[-1] == "2 steps: 1 ok, 0 warn, 1 failed"
    assert sh("ok one; summary").returncode == 0


def test_no_escape_codes_when_not_a_terminal() -> None:
    """AC-UI2.3: piped output is plain."""
    got = sh("step t; ok a; warn b; fail c; summary")
    assert ESC not in got.stdout


def test_colour_on_a_terminal_unless_no_color() -> None:
    """AC-UI2.4: colours when forced (a terminal), none with NO_COLOR; four distinct colours."""
    code = "step t; ok a; warn b; fail c"
    coloured = sh(code, FORCE_COLOR="1").stdout
    assert {"34", "32", "33", "31"} <= set(re.findall(r"\x1b\[(\d+)m", coloured))
    assert ESC not in sh(code, FORCE_COLOR="1", NO_COLOR="1").stdout


def test_publish_never_calls_sudo_and_uses_rsync() -> None:
    """AC-UI2.6: rsync -rt --delete and chmod a+rX into the Pi folder; sudo only inside the chown hint."""
    text = (ROOT / "scripts" / "ci/publish_pi.sh").read_text()
    code = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
    assert all("chown" in ln for ln in code if "sudo" in ln)
    assert "rsync -rt --delete" in text and "chmod -R a+rX" in text or "chmod a+rX" in text
    assert DEST in text


def test_publish_stops_clearly_when_the_folder_is_not_writable(tmp_path: Path) -> None:
    """AC-UI2.7: failed, a message and the exact chown command, exit not 0, nothing published."""
    got = run_script("ci/publish_pi.sh", PUBLISH_DEST="/proc/nope/oncall-agent")
    assert got.returncode != 0 and "  failed " in got.stdout and "not writable" in got.stdout
    assert "sudo chown -R $USER /proc/nope/oncall-agent" in got.stdout
    assert "sudo chown -R \\$USER $dest" in (ROOT / "scripts" / "ci/publish_pi.sh").read_text()  # default is DEST


def test_publish_dry_run_needs_no_write_access() -> None:
    """AC-UI2.8: staged in a temp folder, ok, exit 0, even with an unwritable target."""
    got = run_script("ci/publish_pi.sh", "--dry-run", PUBLISH_DEST="/proc/nope/oncall-agent")
    assert (
        got.returncode == 0 and "nothing published" in got.stdout and "failed" not in got.stdout.replace("0 failed", "")
    )


def test_publish_copies_into_a_writable_folder(tmp_path: Path) -> None:
    """AC-UI2.6: a real copy into a writable folder works with rsync and leaves it world readable."""
    dest = tmp_path / "site"
    (dest).mkdir()
    (dest / "stale.txt").write_text("old")
    got = run_script("ci/publish_pi.sh", PUBLISH_DEST=str(dest))
    assert got.returncode == 0, got.stdout + got.stderr
    assert (dest / "index.html").exists() and not (dest / "stale.txt").exists()
    assert (dest / "index.html").stat().st_mode & stat.S_IROTH


def test_every_shell_line_starts_with_the_time_and_never_goes_back() -> None:
    """AC-UI6.1: step, ok, warn, fail and summary lines carry HH:MM:SS, in order, with or without colour."""
    for env in ({}, {"FORCE_COLOR": "1"}):
        out = sh("step t; ok a; warn b; fail c; summary", **env).stdout.splitlines()
        assert len(out) == 5
        times = [re.match(r"(?:\x1b\[\d+m)?(\d\d:\d\d:\d\d) ", ln) or ln for ln in out]
        assert all(not isinstance(m, str) for m in times), out
        stamps = [m.group(1) for m in times]
        assert stamps == sorted(stamps)
