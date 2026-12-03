"""Gemini REST client with function calling and a model fallback chain.
Raw HTTP on purpose: no SDK, nothing hidden."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Any

import requests

FALLBACK_MODELS = ("gemini-flash-latest", "gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite")
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
RETRY_STATUS = (429, 500, 503)


class LLMError(Exception):
    """The LLMError helper."""

    pass


@dataclass
class LLMResponse:
    """The LLMResponse helper."""

    content: dict[str, Any]  # {"role": "model", "parts": [...]}, appended to history verbatim
    usage: dict[str, Any] = field(default_factory=dict)


class GeminiClient:
    """`model` is the model that answered last (or the first choice before any call)."""

    def __init__(
        self, model: str | None = None, api_key: str | None = None, timeout: int = 90, retries: int = 3
    ) -> None:
        """Set up the instance."""
        first = model or os.environ.get("GEMINI_MODEL", "")
        self.chain = list(dict.fromkeys([m for m in (first, *FALLBACK_MODELS) if m]))
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY", "")
        if not self.api_key:
            raise LLMError("GEMINI_API_KEY is not set (env var or .env file)")
        self.timeout, self.retries = timeout, retries
        self.model = self.chain[0]

    def generate(
        self, system: str, history: list[dict[str, Any]], decls: list[dict[str, Any]], only: list[str] | None = None
    ) -> LLMResponse:
        """One model turn. `only` forces a call to one of the named functions (used at the step budget)."""
        mode = {"mode": "ANY", "allowedFunctionNames": only} if only else {"mode": "AUTO"}
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": history,
            "tools": [{"functionDeclarations": decls}],
            "toolConfig": {"functionCallingConfig": mode},
            "generationConfig": {"temperature": 0.2},
        }
        data = self._post_with_fallback(body)
        cand = (data.get("candidates") or [{}])[0]
        usage = data.get("usageMetadata", {})
        return LLMResponse(
            cand.get("content") or {"role": "model", "parts": []},
            {"prompt": usage.get("promptTokenCount", 0), "output": usage.get("candidatesTokenCount", 0)},
        )

    def _post_with_fallback(self, body: dict[str, Any]) -> dict[str, Any]:
        """Try the last good model first, then the rest of the chain."""
        order = [self.model] + [m for m in self.chain if m != self.model]
        errors = []
        for model in order:
            try:
                data = self._post(model, body)
            except LLMError as e:
                errors.append(f"{model}: {e}")
                continue
            self.model = model
            return data
        raise LLMError("all models failed: " + " | ".join(errors))

    def _post(self, model: str, body: dict[str, Any]) -> dict[str, Any]:
        """Post."""
        last = ""
        for attempt in range(self.retries):
            data, last, retry = self._try_once(model, body)
            if data is not None:
                return data
            if not retry:
                break
            if attempt < self.retries - 1:
                time.sleep(2**attempt)
        raise LLMError(last)

    def _try_once(self, model: str, body: dict[str, Any]) -> tuple[dict[str, Any] | None, str, bool]:
        """One request: return (data, error text, whether a retry makes sense)."""
        try:
            r = requests.post(
                URL.format(model=model), json=body, timeout=self.timeout, headers={"x-goog-api-key": self.api_key}
            )
        except requests.RequestException as e:
            return None, type(e).__name__, True
        if r.status_code == 200:
            data: dict[str, Any] = r.json()
            return data, "", False
        return None, f"HTTP {r.status_code}: {r.text[:160]}", r.status_code in RETRY_STATUS
