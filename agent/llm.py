"""Gemini REST client with function calling. Raw HTTP on purpose: no SDK, nothing hidden."""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field

import requests

DEFAULT_MODEL = "gemini-2.5-flash"
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


class LLMError(Exception):
    pass


@dataclass
class LLMResponse:
    content: dict  # {"role": "model", "parts": [...]}, appended to history verbatim
    usage: dict = field(default_factory=dict)


class GeminiClient:
    def __init__(self, model: str | None = None, api_key: str | None = None, timeout: int = 60) -> None:
        self.model = model or os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY", "")
        if not self.api_key:
            raise LLMError("GEMINI_API_KEY is not set (env var or .env file)")
        self.timeout = timeout

    def generate(self, system: str, history: list[dict], decls: list[dict],
                 only: list[str] | None = None) -> LLMResponse:
        """One model turn. `only` forces a call to one of the named functions (used at the step budget)."""
        mode = {"mode": "ANY", "allowedFunctionNames": only} if only else {"mode": "AUTO"}
        body = {"systemInstruction": {"parts": [{"text": system}]}, "contents": history,
                "tools": [{"functionDeclarations": decls}], "toolConfig": {"functionCallingConfig": mode},
                "generationConfig": {"temperature": 0.2}}
        data = self._post(body)
        cand = (data.get("candidates") or [{}])[0]
        usage = data.get("usageMetadata", {})
        return LLMResponse(cand.get("content") or {"role": "model", "parts": []},
                           {"prompt": usage.get("promptTokenCount", 0), "output": usage.get("candidatesTokenCount", 0)})

    def _post(self, body: dict) -> dict:
        last = ""
        for attempt in range(3):
            try:
                r = requests.post(URL.format(model=self.model), json=body, timeout=self.timeout,
                                  headers={"x-goog-api-key": self.api_key})
            except requests.RequestException as e:
                last = type(e).__name__
            else:
                if r.status_code == 200:
                    return r.json()
                last = f"HTTP {r.status_code}: {r.text[:200]}"
                if r.status_code not in (429, 500, 503):
                    break
            time.sleep(2 ** attempt)
        raise LLMError(f"Gemini call failed: {last}")
