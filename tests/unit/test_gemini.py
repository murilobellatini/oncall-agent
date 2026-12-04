"""Gemini client: retries, then falls back to the next model (HTTP mocked)."""

import re

from incident_agent.llm import gemini


class Resp:
    """The Resp helper."""

    def __init__(self, code, body=None):
        """Set up the instance."""
        self.status_code, self._body, self.text = code, body or {}, str(code)

    def json(self):
        """Json."""
        return self._body


def test_fallback_after_503(monkeypatch):
    """Check that fallback after 503."""
    calls = []

    def fake_post(url, **kw):
        """Fake post."""
        calls.append(url)
        ok = "gemini-3.5-flash" in url
        return (
            Resp(200, {"candidates": [{"content": {"role": "model", "parts": [{"text": "hi"}]}}]}) if ok else Resp(503)
        )

    monkeypatch.setattr(gemini.requests, "post", fake_post)
    monkeypatch.setattr(gemini.time, "sleep", lambda s: None)
    client = gemini.GeminiClient(model="gemini-flash-latest", api_key="x", out=lambda s: None)
    out = client.generate("sys", [], [])
    assert client.model == "gemini-3.5-flash" and out.content["parts"][0]["text"] == "hi"
    assert len(calls) == 4  # 3 tries on the first model, then 1 success on the next


OK = {"candidates": [{"content": {"role": "model", "parts": [{"text": "hi"}]}}]}


def test_waiting_is_visible_busy_retry_and_timeout_fallback(monkeypatch):
    """AC-UI5.1, AC-UI5.2: calling, retry (fake 503) and fallback (fake slow model) lines."""
    raw, calls = [], []

    def fake_post(url, **kw):
        """First model answers 503, second hangs, third answers."""
        calls.append(url)
        if "gemini-3.5-flash-lite" in url:
            raise gemini.requests.Timeout()
        return Resp(200, OK) if "gemini-3.1-flash-lite" in url else Resp(503)

    monkeypatch.setattr(gemini.requests, "post", fake_post)
    monkeypatch.setattr(gemini.time, "sleep", lambda s: None)
    client = gemini.GeminiClient(api_key="x", out=raw.append, live=False)
    assert client.generate("s", [], []).content["parts"][0]["text"] == "hi"
    lines = [ln.split(" ", 1)[1] for ln in raw]  # drop the time prefix (checked in test_run_progress)
    assert all(re.match(r"\d\d:\d\d:\d\d ", ln) for ln in raw)  # AC-UI6.1
    assert "  calling gemini-3.5-flash ..." in lines
    assert "  Gemini busy (503), retry 2 of 3" in lines and "  Gemini busy (503), retry 3 of 3" in lines
    assert "  no answer in 20s, trying gemini-3.1-flash-lite" in lines
    assert sum("gemini-3.5-flash-lite" in u for u in calls) == 1  # a hanging model is not retried


def test_timeout_is_about_20s_and_configurable(monkeypatch):
    """AC-UI5.3: default 20 s, GEMINI_TIMEOUT or timeout= changes it, and it is the request timeout."""
    seen = []
    monkeypatch.setattr(gemini.requests, "post", lambda url, **kw: seen.append(kw["timeout"]) or Resp(200, OK))
    monkeypatch.delenv("GEMINI_TIMEOUT", raising=False)
    gemini.GeminiClient(api_key="x", out=lambda s: None).generate("s", [], [])
    monkeypatch.setenv("GEMINI_TIMEOUT", "7")
    gemini.GeminiClient(api_key="x", out=lambda s: None).generate("s", [], [])
    gemini.GeminiClient(api_key="x", timeout=3, out=lambda s: None).generate("s", [], [])
    assert seen == [20, 7, 3]


def test_chain_starts_with_models_that_answer():
    """AC-UI5.4: gemini-flash-latest (hangs in a live test) is last; the answering models come first."""
    assert gemini.FALLBACK_MODELS[:3] == ("gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite")
    assert gemini.FALLBACK_MODELS[-1] == "gemini-flash-latest"


def test_live_counter_only_when_asked(monkeypatch, capsys):
    """AC-UI5.1: the "waiting Ns" counter shows on a terminal (live=True) and never otherwise."""
    monkeypatch.setattr(gemini.requests, "post", lambda url, **kw: (gemini.time.sleep(1.3), Resp(200, OK))[1])
    gemini.GeminiClient(api_key="x", out=lambda s: None, live=True).generate("s", [], [])
    assert "waiting 1s" in capsys.readouterr().out
    gemini.GeminiClient(api_key="x", out=lambda s: None, live=False).generate("s", [], [])
    assert "waiting" not in capsys.readouterr().out
