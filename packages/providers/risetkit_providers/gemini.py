"""Google Gemini REST adapter (generateContent).

NOTE: this adapter is contract-tested with mocked HTTP only. It has NOT been
verified against a live Gemini endpoint because no test credentials were
available. Per ARCHITECTURE §4.5, do not claim P0 verification until a live
smoke test is actually run.
"""

from __future__ import annotations

from typing import TypeVar

import httpx
from pydantic import BaseModel
from risetkit_core.ports.providers import ProviderError

from risetkit_providers.base import parse_structured

T = TypeVar("T", bound=BaseModel)

_DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"


class GeminiProvider:
    name = "gemini"

    def __init__(
        self,
        api_key: str,
        base_url: str = _DEFAULT_BASE_URL,
        client: httpx.Client | None = None,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._client = client

    def generate_structured(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[T],
        temperature: float = 0.0,
        max_output_tokens: int | None = None,
        timeout: float = 30.0,
    ) -> T:
        generation_config: dict[str, object] = {
            "temperature": temperature,
            "responseMimeType": "application/json",
        }
        if max_output_tokens is not None:
            generation_config["maxOutputTokens"] = max_output_tokens
        payload: dict[str, object] = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": generation_config,
        }
        post = self._client.post if self._client is not None else httpx.post
        try:
            response = post(
                f"{self._base_url}/models/{model}:generateContent",
                headers={
                    "x-goog-api-key": self._api_key,
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=timeout,
            )
        except httpx.HTTPError as exc:
            raise ProviderError(
                "provider_unreachable", "Provider request failed"
            ) from exc

        if response.status_code == 401 or response.status_code == 403:
            raise ProviderError("invalid_credentials", "Provider rejected credentials")
        if response.status_code == 429:
            raise ProviderError("rate_limited", "Provider rate limit reached")
        if response.status_code >= 500:
            raise ProviderError("provider_unavailable", "Provider is unavailable")
        if not response.is_success:
            raise ProviderError("provider_error", "Provider rejected the request")

        try:
            text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise ProviderError(
                "invalid_provider_response", "Provider response had no text content"
            ) from exc
        if not isinstance(text, str):
            raise ProviderError(
                "invalid_provider_response", "Provider response had no text content"
            )
        return parse_structured(text, response_schema)
