"""Gemini client: retries, then falls back to the next model (HTTP mocked)."""

from incident_agent.llm import gemini


class Resp:
    def __init__(self, code, body=None):
        self.status_code, self._body, self.text = code, body or {}, str(code)

    def json(self):
        return self._body


def test_fallback_after_503(monkeypatch):
    calls = []

    def fake_post(url, **kw):
        calls.append(url)
        ok = "gemini-3.5-flash" in url
        return (
            Resp(200, {"candidates": [{"content": {"role": "model", "parts": [{"text": "hi"}]}}]}) if ok else Resp(503)
        )

    monkeypatch.setattr(gemini.requests, "post", fake_post)
    monkeypatch.setattr(gemini.time, "sleep", lambda s: None)
    client = gemini.GeminiClient(api_key="x")
    out = client.generate("sys", [], [])
    assert client.model == "gemini-3.5-flash" and out.content["parts"][0]["text"] == "hi"
    assert len(calls) == 4  # 3 tries on the first model, then 1 success on the next
