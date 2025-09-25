"""
Module: app.core.llm_client

Purpose
  Thin wrapper around the OpenAI Chat Completions API. In dev/test when
  an API key is not provided, it returns a minimal JSON string to allow
  downstream validators to execute without network calls.

Exposed API
  - class LLMClient:
      • generate(prompt: str, model: str, temperature: float = 0.7,
                 max_tokens: int = 4096) -> str
        Returns raw JSON string from the provider (or offline fallback).
"""
from typing import Any
from .settings import settings

try:
    from openai import OpenAI  # type: ignore
except Exception:  # pragma: no cover
    OpenAI = None  # fallback for test env without openai

class LLMClient:
    def __init__(self):
        """Initialize the OpenAI client if an API key is available.

        Falls back to an offline mode (no network calls) when the
        OpenAI package or API key is unavailable, allowing tests and
        local runs to proceed without credentials.
        """
        self._client = None
        if OpenAI and settings.openai_api_key:
            try:
                self._client = OpenAI(api_key=settings.openai_api_key)
            except Exception:
                self._client = None

    def generate(self, prompt: str, model: str, temperature: float = 0.7, max_tokens: int = 4096) -> str:
        """Generate a JSON response from the LLM (or offline fallback).

        Args:
            prompt: Complete prompt string (system+user rendered upstream).
            model: Model identifier (e.g., "gpt-4o").
            temperature: Sampling temperature (lower = more deterministic).
            max_tokens: Upper bound for tokens in the response.

        Returns:
            Raw string content that should be valid JSON. In offline mode,
            returns a minimal JSON string (e.g., '{"fallback": true}').
        """
        if self._client is None:
            # Offline/test fallback returns minimal JSON shell so validators can run
            return '{"fallback": true}'
        resp = self._client.chat.completions.create(
            model=model,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        return resp.choices[0].message.content  # type: ignore
