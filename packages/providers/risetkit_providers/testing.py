"""Deterministic fake provider for CI and tests (no network, no secrets)."""

from __future__ import annotations

from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class FakeProvider:
    """Returns a fixed structured response, or raises a configured error."""

    name = "fake"

    def __init__(self, response: BaseModel | None = None, error_code: str = "") -> None:
        self._response = response
        self._error_code = error_code
        self.calls: list[dict[str, object]] = []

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
        self.calls.append(
            {
                "model": model,
                "system_prompt": system_prompt,
                "user_prompt": user_prompt,
                "timeout": timeout,
            }
        )
        if self._error_code:
            from risetkit_core.ports.providers import ProviderError

            raise ProviderError(self._error_code, "Fake provider error")
        if self._response is None:
            raise RuntimeError("FakeProvider has no configured response")
        return response_schema.model_validate(self._response.model_dump(mode="json"))
