"""LLM provider port.

Provider-specific request/response mapping lives in adapters. The core only
knows this protocol. Secrets are passed to adapters at construction time and
must never be returned through this interface.
"""

from __future__ import annotations

from typing import Protocol, TypeVar

T = TypeVar("T")


class ProviderError(RuntimeError):
    """Normalised provider failure, safe to surface to callers."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class LLMProvider(Protocol):
    """Minimal structured-generation contract (ARCHITECTURE §4.5)."""

    name: str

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
    ) -> T: ...
