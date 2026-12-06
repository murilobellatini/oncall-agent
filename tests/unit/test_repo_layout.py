"""The repo stays tidy: few folders, one job each, one map, no broken paths (SPEC-v0.36.0 TD1 to TD4)."""

import re
import subprocess
import sys
from importlib import util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FOLDERS = {"src", "tests", "specs", "docs", "scripts", ".github"}
ALLOWED_TOP = FOLDERS | {"scenarios", ".claude", ".cursor", ".gitignore", ".env.example"} | {
    "README.md", "AGENTS.md", "CLAUDE.md", "GEMINI.md", "CONSTITUTION.md", "CONTRIBUTING.md", "SECURITY.md",
    "CHANGELOG.md", "VERSION", "LICENSE", "NOTICE", "run.py", "setup.sh", "mypy.ini", "pytest.ini", "ruff.toml",
    "requirements.txt", "requirements-dev.txt",
}  # fmt: skip
SITE = {"index.html", "deck.html", "deck.css", "deck.js", "deck-data.js"}


def tracked() -> list[str]:
    """Return the tracked files (also the new ones not yet committed)."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True
    ).stdout
    return [p for p in out.splitlines() if (ROOT / p).exists()]


def load(name: str):  # noqa: ANN201
    """Import a script by file name."""
    spec = util.spec_from_file_location(name, ROOT / "scripts" / name)
    assert spec and spec.loader
    mod = util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def job_line(path: Path) -> str:
    """The first line of a README after the front matter (images skipped)."""
    text = re.sub(r"\A---\n.*?\n---\n", "", path.read_text(), flags=re.S)
    return next(line for line in text.splitlines() if line.strip() and not line.startswith("!["))


def test_top_level_entries_are_allowed() -> None:
    """AC-TD1.1: every top-level entry is in the allowed list."""
    top = {p.split("/")[0] for p in tracked()}
    assert top - ALLOWED_TOP == set()
    assert top >= FOLDERS


def index_name(folder: str) -> str:
    """The index file of a top-level folder: INDEX.md for .github (so the root README wins), README.md elsewhere."""
    return "INDEX.md" if folder == ".github" else "README.md"


def test_each_folder_readme_names_its_one_job() -> None:
    """AC-TD1.2, AC-LP1.2: each top-level folder has an index whose first line says its job; root README exists."""
    assert (ROOT / "README.md").exists()
    for folder in sorted(FOLDERS):
        readme = ROOT / folder / index_name(folder)
        assert readme.exists(), folder
        assert re.match(r"# [\w.]+: \S.{8,}", job_line(readme)), (folder, job_line(readme))


def test_docs_has_few_loose_files_and_site_and_assets_are_split() -> None:
    """AC-TD1.3: at most 25 direct files in docs/; site files and images live in subfolders."""
    direct = [p for p in tracked() if p.startswith("docs/") and p.count("/") == 1]
    assert len(direct) <= 25
    assert not [p for p in direct if not p.endswith(".md")]
    assert {p.name for p in (ROOT / "docs" / "site").iterdir()} >= SITE
    assert (ROOT / "docs" / "assets" / "diagrams").is_dir() and (ROOT / "docs" / "assets" / "banners").is_dir()
    assert not (ROOT / "docs" / "diagrams").exists() and not (ROOT / "docs" / "banners").exists()


LINK = re.compile(
    r"(?<!\!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|!\[[^\]]*\]\(([^)\s]+)\)|(?:src|href)=\"([^\"]+)\""
)
GH = re.compile(r"github\.com/murilobellatini/oncall-agent/(?:blob|tree)/main/([^\s)\"#]+)")
LIVE_MD = [
    p
    for p in tracked()
    if p.endswith(".md")
    and not p.startswith(("specs/releases/", "docs/reference/", "tests/fixtures/"))
    and p != "CHANGELOG.md"
]


def broken_links(rel: str) -> list[tuple[str, str]]:
    """Relative links, images and repo blob links of one Markdown file that point at nothing."""
    text = (ROOT / rel).read_text()
    targets = [next(g for g in m.groups() if g) for m in LINK.finditer(text)]
    local = [t for t in targets if not re.match(r"(https?:|mailto:|#|data:)", t) and not re.search(r"vX|<|/id\.svg", t)]
    missing = [t for t in local if not (ROOT / rel).parent.joinpath(t.split("#")[0]).resolve().exists()]
    missing += [t for t in GH.findall(text) if "<" not in t and not (ROOT / t.rstrip(".,;:")).exists()]
    return [(rel, t) for t in missing]


def test_no_broken_relative_links_in_markdown() -> None:
    """AC-TD2.1: every relative link and image in the live Markdown points at a file that exists."""
    assert [bad for rel in LIVE_MD for bad in broken_links(rel)] == []


def test_site_pages_and_deck_links_exist() -> None:
    """AC-TD2.1: images of the site resolve from docs/site, repo links of the site name real files."""
    broken = []
    for page in ("index.html", "deck.html"):
        html = (ROOT / "docs" / "site" / page).read_text()
        refs = re.findall(r"(?:src|data-src|href)=\"([^\"#]+\.(?:svg|png|js|css))\"", html)
        broken += [
            (page, r) for r in refs if not r.startswith("http") and not (ROOT / "docs" / "site" / r).resolve().exists()
        ]
        broken += [(page, r) for r in re.findall(r'data-gh="blob/main/([^"#]+)"', html) if not (ROOT / r).exists()]
    assert broken == []


PATH_PAT = re.compile(r"(?<![\w./-])((?:docs|specs|src|tests|scripts)/[\w./-]*)")


def missing_paths(rel: str) -> list[tuple[str, str]]:
    """Repo paths named in one tooling file that do not exist (templates and patterns are skipped)."""
    text = (ROOT / rel).read_text()
    found = []
    for m in PATH_PAT.finditer(text):
        path, after = m.group(1).rstrip("/.,"), text[m.end() : m.end() + 1]
        pattern = after in "{$*<[(" or path.endswith(("-", "_")) or re.search(r"\.\.\.|NNNN|vX|-v\d+\.\d+\.\d+$", path)
        if not pattern and not (ROOT / path).exists():
            found.append((rel, path))
    return found


def test_paths_named_in_tooling_exist() -> None:
    """AC-TD2.2: every docs/, specs/, src/, tests/ or scripts/ path named in scripts, CI, hooks and config exists."""
    config = {"pytest.ini", "mypy.ini", "ruff.toml", "setup.sh"}
    files = [p for p in tracked() if p.startswith(("scripts/", ".github/")) or p in config]
    skip = {"scripts/checks/check_code.py legacy"}
    files = [p for p in files if p not in skip and not p.endswith(".json")]
    assert [bad for rel in files for bad in missing_paths(rel)] == []


def test_publish_script_copies_only_existing_site_files() -> None:
    """AC-TD2.3: every source of publish_pi.sh exists, and docs/reference is never copied."""
    script = (ROOT / "scripts" / "ci/publish_pi.sh").read_text()
    copied = re.findall(r"docs/(?:site|assets)/[\w./-]+", script)
    assert copied and all((ROOT / c).exists() for c in copied)
    assert not re.search(r"^(cp|rsync).*docs/reference", script, re.M)
    assert "../assets/" in script and "--dry-run" in script


def test_publish_dry_run_flattens_to_the_same_site() -> None:
    """AC-TD2.3: the staged copy keeps the published layout: index.html, deck.html and diagrams/ at the root."""
    done = subprocess.run(["bash", "scripts/ci/publish_pi.sh", "--dry-run"], cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    stage = Path(done.stdout.split("staged in ")[1].split(":")[0])
    try:
        assert (stage / "index.html").exists() and (stage / "deck.html").exists() and (stage / "og.png").exists()
        assert (stage / "diagrams" / "dark" / "loop.svg").exists() and (stage / "banners" / "hero.svg").exists()
        assert not (stage / "reference").exists()
        for page in ("index.html", "deck.html"):
            html = (stage / page).read_text()
            assert "../assets" not in html
            assert all(
                (stage / r).exists() for r in re.findall(r"(?:src|data-src)=\"((?:diagrams|banners)/[^\"]+)\"", html)
            )
    finally:
        subprocess.run(["rm", "-rf", str(stage)], check=False)


def test_readme_has_map_picture_and_one_line_per_audience() -> None:
    """AC-TD3.1: the README holds the folder map, the architecture picture and an entry per audience."""
    text = (ROOT / "README.md").read_text()
    assert "docs/assets/diagrams/architecture.svg" in text
    assert all(f"`{f}/`" in text for f in FOLDERS)
    for audience in ("A reviewer", "A developer", "An AI coding tool"):
        assert re.search(rf"\| \*\*{audience}\*\* \|", text), audience


def test_readme_links_changelog_instead_of_a_table() -> None:
    """AC-RN1.1: the README has one link to CHANGELOG.md and no What's new release table."""
    text = (ROOT / "README.md").read_text()
    assert "(CHANGELOG.md)" in text
    assert "What's new" not in text
    assert "| Release |" not in text
    assert "releases/tag/v" not in text


def missing_named(rel: str, base: Path) -> list[tuple[str, str]]:
    """Paths in backticks and relative links of one file that do not exist."""
    text = (ROOT / rel).read_text()
    names = re.findall(r"`((?:\.claude|docs|specs|src|tests|scripts)/[\w./-]*[\w/])`", text)
    names = [n for n in names if "*" not in n and not re.search(r"vX|PRD-v|SPEC-v", n)]
    bad = [(rel, n) for n in names if not (ROOT / n).exists()]
    return bad + [(rel, n) for n in re.findall(r"\]\(([\w./-]+)\)", text) if not (base / n).exists()]


def test_agents_and_docs_index_name_real_paths() -> None:
    """AC-TD3.2: every path AGENTS.md and docs/README.md name exists."""
    bad = missing_named("AGENTS.md", ROOT) + missing_named("docs/README.md", ROOT / "docs")
    assert bad == []


def stale_diagrams(diagrams) -> list[tuple[bool, str]]:  # noqa: ANN001
    """Diagrams whose committed light or dark file differs from what the generator writes now."""
    stale = []
    for dark in (False, True):
        diagrams.DARK = dark
        base = diagrams.OUT / "dark" if dark else diagrams.OUT
        # sdd-stats holds live counts of tests and specs, so it is not compared byte for byte.
        stale += [
            (dark, n) for n, fn in diagrams.DIAGRAMS if n != "sdd-stats" and (base / f"{n}.svg").read_text() != fn()
        ]
    diagrams.DARK = False
    return stale


def test_generators_write_to_assets_and_match_the_committed_files() -> None:
    """AC-TD4.1: the generators target docs/assets and reproduce the committed images."""
    diagrams, banners = load("generators/make_diagrams.py"), load("generators/make_diagrams.py")
    assert diagrams.OUT == ROOT / "docs" / "assets" / "diagrams"
    assert banners.BANNER_OUT == ROOT / "docs" / "assets" / "banners"
    assert stale_diagrams(diagrams) == []


def test_architecture_picture_names_the_folders_and_layers() -> None:
    """AC-TD4.2: the generated picture names the 6 folders and the 6 layers."""
    svg = (ROOT / "docs" / "assets" / "diagrams" / "architecture.svg").read_text()
    for folder in ("src", "tests", "specs", "docs", "scripts", ".github"):
        assert f">{folder}/<" in svg or folder == "src" and "src/incident_agent/" in svg, folder
    for layer in ("core", "llm", "tools", "safety", "report", "sim"):
        assert f">{layer}<" in svg, layer


def test_nothing_is_left_at_the_old_paths() -> None:
    """AC-TD2.4: moved files are gone from their old place, so the suite runs on the new layout only."""
    old = ["index.html", "deck.html", "deck.js", "deck.css", "og.png", "banners/hero.svg", "diagrams/loop.svg"]
    old += ["INTERVIEW_PLAYBOOK.md", "market-benchmark.md", "industry-ai-fit.md"]
    assert [o for o in old if (ROOT / "docs" / o).exists()] == []


def test_github_folder_has_no_readme_so_the_root_readme_is_the_landing_page() -> None:
    """AC-LP1.1: .github holds no README*.md, which GitHub would show before the root README.md."""
    names = [p.split("/")[-1] for p in tracked() if p.startswith(".github/")]
    assert [n for n in names if re.fullmatch(r"README[^/]*\.md", n, re.I)] == []
    assert (ROOT / ".github" / "INDEX.md").exists()


def test_no_doc_links_the_old_github_readme_and_the_index_is_linked() -> None:
    """AC-LP1.3: README.md, AGENTS.md and docs/README.md avoid .github/README.md and link .github/INDEX.md."""
    texts = {f: (ROOT / f).read_text() for f in ("README.md", "AGENTS.md", "docs/README.md")}
    assert [f for f, t in texts.items() if ".github/README.md" in t] == []
    assert ".github/INDEX.md" in texts["README.md"]


FLOWS = ROOT / ".github" / "workflows"
CI = FLOWS / "ci.yml"


def workflows() -> dict[str, dict]:
    """Read every workflow by name (PyYAML reads the key `on` as True)."""
    import yaml

    return {p.stem: yaml.safe_load(p.read_text()) for p in sorted(FLOWS.glob("*.yml"))}


def triggers(wf: dict) -> dict:
    """Return the trigger map of a workflow."""
    on = wf.get("on", wf.get(True)) or {}
    return {on: None} if isinstance(on, str) else dict.fromkeys(on) if isinstance(on, list) else on


def ci_steps() -> list[dict]:
    """Return the steps of the one ci.yml job."""
    return workflows()["ci"]["jobs"]["ci"]["steps"]


def step_with(text: str) -> dict:
    """Return the ci.yml step whose run line holds `text`."""
    return next(s for s in ci_steps() if text in s.get("run", ""))


def test_ci_is_one_job_skipped_for_drafts_and_heavy_checks_stay_off_prs() -> None:
    """AC-K1.1: one job, skipped for drafts; e2e, pip-audit and gitleaks run only off pull requests."""
    ci = workflows()["ci"]
    assert list(ci["jobs"]) == ["ci"] and "pull_request" in triggers(ci)
    assert "github.event.pull_request.draft == false" in ci["jobs"]["ci"]["if"]
    assert "schedule" not in triggers(ci)
    for needle in ("pip-audit", "gitleaks"):
        assert step_with(needle)["if"] == "env.HEAVY == 'true'"
    assert "env.HEAVY != 'true'" in step_with("--ignore=tests/e2e")["if"]
    assert "playwright install" in step_with("playwright install")["run"]
    assert "HEAVY: ${{ github.event_name != 'pull_request' }}" in CI.read_text()


def test_text_edit_skips_install_lint_types_and_tests() -> None:
    """AC-K1.3: on an edited PR text the install, lint, types and test steps are skipped."""
    assert "CODE: ${{ github.event.action != 'edited' }}" in CI.read_text()
    for name in ("Install Python", "Install runtime", "Lint and format", "Types (mypy", "Tests, no network"):
        step = next(s for s in ci_steps() if s["name"].startswith(name))
        assert "env.CODE == 'true'" in step["if"], name


def test_a_schedule_is_refused() -> None:
    """AC-K2.3: only the nightly has a schedule, so CI minutes are spent on pushes, pull requests and one nightly."""
    assert all("schedule" not in triggers(wf) for name, wf in workflows().items() if name != "nightly-run")


def test_folded_workflows_keep_their_scripts_and_flags() -> None:
    """AC-K3.1: ci.yml runs the folded scripts with the same flags; --draft only on drafts."""
    text = CI.read_text()
    for needle in (
        "gates.py open --text",
        "gates.py close --text",
        "check_spec_pair.py $READY --text",
        "releases.py check --base",
        "check_links.py --text",
        "check_commit_msg.py --text",
        "gates.py go $DRAFT --text",
    ):
        assert needle in text, needle
    assert "DRAFT: ${{ github.event.pull_request.draft && '--draft' || '' }}" in text
    assert "READY: ${{ github.event.pull_request.draft && '' || '--ready' }}" in text
    assert not (FLOWS / "close-gate.yml").exists()
    issue = workflows()["open-items"]
    assert triggers(issue) == {"issues": {"types": ["edited"]}}
    assert "Check before closing" in issue["jobs"]["open-items"]["if"]


def test_nightly_runs_every_night_and_by_hand() -> None:
    """AC-K4.1: nightly-run has a schedule (every night until the owner turns it off) and workflow_dispatch."""
    nightly = workflows()["nightly-run"]
    assert "workflow_dispatch" in triggers(nightly) and "schedule" in triggers(nightly)
    assert len(nightly["jobs"]) == 1


def test_dependabot_is_paused_with_both_ecosystems() -> None:
    """AC-K4.2: dependabot.yml keeps pip and github-actions with open-pull-requests-limit 0."""
    import yaml

    data = yaml.safe_load((ROOT / ".github" / "dependabot.yml").read_text())
    eco = {u["package-ecosystem"]: u for u in data["updates"]}
    assert set(eco) == {"pip", "github-actions"}
    assert all(u["open-pull-requests-limit"] == 0 for u in eco.values())
