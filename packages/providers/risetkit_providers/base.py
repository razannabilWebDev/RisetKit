"""Shared helpers for provider adapters."""

from __future__ import annotations

import json
import re

from pydantic import BaseModel, ValidationError
from risetkit_core.ports.providers import ProviderError


def parse_structured[T: BaseModel](text: str, schema: type[T]) -> T:
    """Parse a model's JSON output into a typed schema.

    Strips common Markdown code fences but nothing else. Invalid structured
    output is a provider failure, never silently accepted.
    """
    cleaned = text.strip()
    fenced = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, re.DOTALL)
    if fenced:
        cleaned = fenced.group(1).strip()
    try:
        payload = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ProviderError("invalid_json", "Model output was not valid JSON") from exc
    try:
        return schema.model_validate(payload)
    except ValidationError as exc:
        raise ProviderError(
            "invalid_structured_output", "Model output did not match the schema"
        ) from exc


def redact(text: str, secrets: tuple[str, ...]) -> str:
    """Replace any known secret occurrences before logging or surfacing text."""
    result = text
    for secret in secrets:
        if secret:
            result = result.replace(secret, "[REDACTED]")
    return result
