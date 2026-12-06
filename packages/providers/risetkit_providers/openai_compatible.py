"""OpenAI-compatible chat-completions adapter.

Works with any endpoint implementing the OpenAI-compatible
``/chat/completions`` contract. No SDK dependency: plain HTTP via httpx with a
timeout. The API key is only used in the Authorization header.
"""

from __future__ import annotations

from typing import TypeVar

import httpx
from pydantic import BaseModel
from risetkit_core.ports.providers import ProviderError

from risetkit_providers.base import parse_structured

T = TypeVar("T", bound=BaseModel)

_DEFAULT_BASE_URL = "https://api.openai.com/v1"


class OpenAICompatibleProvider:
    name = "openai-compatible"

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
        payload: dict[str, object] = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "response_format": {"type": "json_object"},
        }
        if max_output_tokens is not None:
            payload["max_tokens"] = max_output_tokens
        post = self._client.post if self._client is not None else httpx.post
        try:
            response = post(
                f"{self._base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=timeout,
            )
        except httpx.HTTPError as exc:
            # Never include the URL/headers (may contain the key).
            raise ProviderError(
                "provider_unreachable", "Provider request failed"
            ) from exc

        if response.status_code == 401:
            raise ProviderError("invalid_credentials", "Provider rejected credentials")
        if response.status_code == 429:
            raise ProviderError("rate_limited", "Provider rate limit reached")
        if response.status_code >= 500:
            raise ProviderError("provider_unavailable", "Provider is unavailable")
        if not response.is_success:
            raise ProviderError("provider_error", "Provider rejected the request")

        try:
            body = response.json()
            content = body["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise ProviderError(
                "invalid_provider_response", "Provider response had no text content"
            ) from exc
        if not isinstance(content, str):
            raise ProviderError(
                "invalid_provider_response", "Provider response had no text content"
            )
        return parse_structured(content, response_schema)
