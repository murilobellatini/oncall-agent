"""Gemini REST client with function calling and a model fallback chain.
Raw HTTP on purpose: no SDK, nothing hidden."""

from __future__ import annotations

import os
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import requests

from incident_agent.clock import stamped

# Models that answered in a live test come first; gemini-flash-latest hung there, so it is the last resort.
FALLBACK_MODELS = ("gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-flash-latest")
DEFAULT_TIMEOUT = 20  # seconds per request, override with GEMINI_TIMEOUT or timeout=
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
RETRY_STATUS = (429, 500, 503)


def env_keys() -> list[str]:
    """The keys in the environment: GEMINI_API_KEY, then GEMINI_API_KEY_2, _3 and so on, as far as they are set."""
    names = ["GEMINI_API_KEY", *(f"GEMINI_API_KEY_{i}" for i in range(2, 10))]
    return [k for n in names if (k := os.environ.get(n, "").strip())]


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
        self,
        model: str | None = None,
        api_key: str | None = None,
        timeout: float | None = None,
        retries: int = 3,
        out: Callable[[str], None] | None = None,
        live: bool | None = None,
        start_key: int = 0,
    ) -> None:
        """Set up the instance."""
        first = model or os.environ.get("GEMINI_MODEL", "")
        self.chain = list(dict.fromkeys([m for m in (first, *FALLBACK_MODELS) if m]))
        self.keys = [api_key] if api_key else env_keys()
        if not self.keys:
            raise LLMError("GEMINI_API_KEY is not set (env var or .env file)")
        self.key_index = start_key % len(self.keys)  # which key this client starts with: runs alternate keys
        self.api_key = self.keys[self.key_index]
        self.timeout = timeout or float(os.environ.get("GEMINI_TIMEOUT") or DEFAULT_TIMEOUT)
        self.retries = retries
        self.out = out or (lambda line: print(line, flush=True))
        self.live = sys.stdout.isatty() if live is None else live  # live "waiting 12s" counter only on a terminal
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

    def complete(self, system: str, prompt: str, temperature: float = 0.0) -> str:
        """One plain answer, no tools: used by the advisory judge, at the given temperature."""
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature, "responseMimeType": "application/json"},
        }
        data = self._post_with_fallback(body)
        parts = ((data.get("candidates") or [{}])[0].get("content") or {}).get("parts") or []
        return "".join(str(p.get("text", "")) for p in parts)

    def _post_with_fallback(self, body: dict[str, Any]) -> dict[str, Any]:
        """Try the last good model first, then the rest of the chain."""
        order = [self.model] + [m for m in self.chain if m != self.model]
        errors = []
        for i, model in enumerate(order):
            try:
                data = self._post(model, body)
            except LLMError as e:
                errors.append(f"{model}: {e}")
                self._say_fallback(str(e), model, order[i + 1 :])
                continue
            self.model = model
            return data
        raise LLMError("all models failed: " + " | ".join(errors))

    def _say_fallback(self, error: str, model: str, rest: list[str]) -> None:
        """One line when a model is given up on and another is tried."""
        if rest:
            why = f"no answer in {self.timeout:g}s" if error == "Timeout" else f"{model} failed"
            self.say(f"  {why}, trying {rest[0]}")

    def say(self, line: str) -> None:
        """Print one progress line with the time in front."""
        self.out(stamped(line))

    def _post(self, model: str, body: dict[str, Any]) -> dict[str, Any]:
        """Post with the current key; on a 429 switch to the next key (before the next model), never logging a key."""
        for tried in range(len(self.keys)):
            try:
                return self._post_one_key(model, body)
            except LLMError as e:
                self._switch_key_or_raise(e, last=tried == len(self.keys) - 1)
        raise LLMError("no key")  # unreachable: the loop returns or raises

    def _switch_key_or_raise(self, error: LLMError, last: bool) -> None:
        """On a 429 with another key left, move to it and say which (number only); otherwise raise the error."""
        if not str(error).startswith("HTTP 429") or last:
            raise error
        self.key_index = (self.key_index + 1) % len(self.keys)
        self.api_key = self.keys[self.key_index]
        self.say(f"  quota used up, using key {self.key_index + 1}/{len(self.keys)}")

    def _post_one_key(self, model: str, body: dict[str, Any]) -> dict[str, Any]:
        """Post with retries on the current key."""
        last = ""
        for attempt in range(self.retries):
            data, last, retry = self._try_once(model, body)
            if data is not None:
                return data
            if not retry:
                break
            if attempt < self.retries - 1:
                code = last.split()[1].rstrip(":") if last.startswith("HTTP ") else last
                self.say(f"  Gemini busy ({code}), retry {attempt + 2} of {self.retries}")
                time.sleep(2**attempt)
        raise LLMError(last)

    def _try_once(self, model: str, body: dict[str, Any]) -> tuple[dict[str, Any] | None, str, bool]:
        """One request: return (data, error text, whether a retry makes sense)."""
        self.say(f"  calling {model} ...")
        stop = self._start_counter()
        try:
            r = requests.post(
                URL.format(model=model), json=body, timeout=self.timeout, headers={"x-goog-api-key": self.api_key}
            )
        except requests.Timeout:
            return None, "Timeout", False  # a hanging model: go to the next one, do not wait again
        except requests.RequestException as e:
            return None, type(e).__name__, True
        finally:
            stop()
        if r.status_code == 200:
            data: dict[str, Any] = r.json()
            return data, "", False
        return None, f"HTTP {r.status_code}: {r.text[:160]}", r.status_code in RETRY_STATUS

    def _start_counter(self) -> Callable[[], None]:
        """On a terminal, show "waiting 12s" live while a request runs; return the function that stops it."""
        if not self.live:
            return lambda: None
        done, t0 = threading.Event(), time.monotonic()

        def tick() -> None:
            """Redraw the elapsed seconds once a second."""
            while not done.wait(1):
                sys.stdout.write(f"\r  waiting {int(time.monotonic() - t0)}s")
                sys.stdout.flush()

        th = threading.Thread(target=tick, daemon=True)
        th.start()

        def stop() -> None:
            """Stop the counter and clear its line."""
            done.set()
            th.join()
            sys.stdout.write("\r" + " " * 20 + "\r")
            sys.stdout.flush()

        return stop
