"""Provider contract tests with mocked HTTP (no live keys, no network)."""

from __future__ import annotations

import httpx
import pytest
from pydantic import BaseModel
from risetkit_core.ports.providers import ProviderError
from risetkit_providers.base import parse_structured, redact
from risetkit_providers.gemini import GeminiProvider
from risetkit_providers.openai_compatible import OpenAICompatibleProvider
from risetkit_providers.testing import FakeProvider


class Output(BaseModel):
    answer: str
    abstained: bool = False


def _client(handler: object) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))  # type: ignore[arg-type]


def test_openai_compatible_parses_json_response() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer secret-key"
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"message": {"content": '{"answer":"From PDF","abstained":false}'}}
                ]
            },
        )

    provider = OpenAICompatibleProvider("secret-key", client=_client(handler))
    result = provider.generate_structured(
        model="test-model",
        system_prompt="sys",
        user_prompt="user",
        response_schema=Output,
    )
    assert result.answer == "From PDF"
    assert result.abstained is False


@pytest.mark.parametrize(
    ("status", "code"),
    [
        (401, "invalid_credentials"),
        (429, "rate_limited"),
        (503, "provider_unavailable"),
    ],
)
def test_provider_errors_are_normalised_and_never_contain_key(
    status: int, code: str
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status, json={"error": "secret-key"})

    provider = OpenAICompatibleProvider("secret-key", client=_client(handler))
    with pytest.raises(ProviderError) as exc:
        provider.generate_structured(
            model="m",
            system_prompt="s",
            user_prompt="u",
            response_schema=Output,
        )
    assert exc.value.code == code
    assert "secret-key" not in str(exc.value)


def test_gemini_contract_maps_structured_response() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["x-goog-api-key"] == "gemini-key"
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {"content": {"parts": [{"text": '{"answer":"Gemini result"}'}]}}
                ]
            },
        )

    provider = GeminiProvider("gemini-key", client=_client(handler))
    result = provider.generate_structured(
        model="gemini-test",
        system_prompt="s",
        user_prompt="u",
        response_schema=Output,
    )
    assert result.answer == "Gemini result"


def test_parse_structured_rejects_invalid_json_and_schema() -> None:
    with pytest.raises(ProviderError) as exc:
        parse_structured("not json", Output)
    assert exc.value.code == "invalid_json"
    with pytest.raises(ProviderError) as exc:
        parse_structured('{"wrong":1}', Output)
    assert exc.value.code == "invalid_structured_output"


def test_fake_provider_is_deterministic() -> None:
    fake = FakeProvider(response=Output(answer="Fake result"))
    result = fake.generate_structured(
        model="m", system_prompt="s", user_prompt="u", response_schema=Output
    )
    assert result.answer == "Fake result"
    assert fake.calls[0]["model"] == "m"


def test_redact_removes_secrets() -> None:
    assert redact("key=abc123 otherwise", ("abc123",)) == "key=[REDACTED] otherwise"
