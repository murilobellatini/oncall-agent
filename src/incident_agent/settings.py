"""Where a setting comes from, so a run says it out loud: the shell, .env or the built-in default."""


def source_of(
    name: str, shell: dict[str, str], dotenv: dict[str, str], flag: str | None = None
) -> tuple[str, str, str]:
    """Return (value, origin text, warning). `shell` is the environment before .env was read.

    The shell wins over .env (load_dotenv never overrides it); a warning says so when it hides another .env value.
    """
    if flag:
        return flag, "from --" + name.lower().replace("gemini_", ""), ""
    if name in shell and name in dotenv and shell[name] != dotenv[name]:
        return shell[name], "from shell, overrides .env", f"{name} in the shell overrides {dotenv[name]!r} in .env"
    if name in shell:
        return shell[name], "from shell", ""
    if name in dotenv:
        return dotenv[name], "from .env", ""
    return "", "default", ""
