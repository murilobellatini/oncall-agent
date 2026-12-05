"""Key rotation: runs alternate keys, a 429 switches key first, no key is ever shown (SPEC-v0.60.0 LS13)."""

from pathlib import Path

import pytest

from incident_agent.llm import gemini

OK = {"candidates": [{"content": {"role": "model", "parts": [{"text": "hi"}]}}]}
K1, K2 = "AIzaFAKEKEYONE", "AQ.FAKEKEYTWO"
ROOT = Path(__file__).resolve().parents[2]


class Resp:
    """A fake HTTP answer."""

    def __init__(self, code: int) -> None:
        """Keep the status and a body."""
        self.status_code, self.text = code, str(code)

    def json(self) -> dict:
        """The body of a good answer."""
        return OK


def _client(monkeypatch: pytest.MonkeyPatch, seen: list[str], lines: list[str], **kw: int) -> gemini.GeminiClient:
    """A client with two env keys whose first key is out of quota; `seen` collects the key of every call."""

    def fake_post(url: str, **k: dict) -> Resp:
        """429 for the first key, 200 for the second."""
        key = k["headers"]["x-goog-api-key"]
        seen.append(key)
        return Resp(429 if key == K1 else 200)

    monkeypatch.setenv("GEMINI_API_KEY", K1)
    monkeypatch.setenv("GEMINI_API_KEY_2", K2)
    monkeypatch.setattr(gemini.requests, "post", fake_post)
    monkeypatch.setattr(gemini.time, "sleep", lambda s: None)
    return gemini.GeminiClient(out=lines.append, live=False, **kw)


def test_keys_are_read_in_order(monkeypatch: pytest.MonkeyPatch) -> None:
    """AC-LS13: GEMINI_API_KEY, then _2, _3 as far as they are set."""
    monkeypatch.setenv("GEMINI_API_KEY", K1)
    monkeypatch.setenv("GEMINI_API_KEY_2", K2)
    monkeypatch.delenv("GEMINI_API_KEY_3", raising=False)
    assert gemini.env_keys() == [K1, K2]


def test_runs_alternate_the_start_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """AC-LS13: the client of run 0 starts on key 1, run 1 on key 2."""
    monkeypatch.setenv("GEMINI_API_KEY", K1)
    monkeypatch.setenv("GEMINI_API_KEY_2", K2)
    assert [gemini.GeminiClient(start_key=i).key_index for i in (0, 1, 2)] == [0, 1, 0]


def test_429_switches_key_before_the_next_model_and_never_shows_a_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """AC-LS13: a 429 moves to key 2 on the same model; the log says `using key 2/2` and holds no key value."""
    seen: list[str] = []
    lines: list[str] = []
    client = _client(monkeypatch, seen, lines)
    client.generate("sys", [], [])
    assert client.model == gemini.FALLBACK_MODELS[0] and client.key_index == 1
    assert seen[-1] == K2 and seen[0] == K1
    text = "\n".join(lines)
    assert "using key 2/2" in text and K1 not in text and K2 not in text


def test_no_key_value_in_saved_runs_or_logs() -> None:
    """AC-LS13: the committed runs and logs hold no `AIza` or `AQ.` key prefix."""
    for path in [
        *(ROOT / "docs").glob("live-runs/**/*"),
        *(ROOT / "docs").glob("sample-runs/*"),
        *(ROOT / "docs").glob("golden/*"),
    ]:
        if path.is_file():
            text = path.read_text()
            assert "AIza" not in text and "AQ." not in text, path.name
