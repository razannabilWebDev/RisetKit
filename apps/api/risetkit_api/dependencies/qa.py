"""Compose the Q&A service from an env-configured provider.

Provider secrets are read here on the server. Nothing in this module returns
an API key to callers. When no key is configured, AI features remain disabled.
"""

from __future__ import annotations

from typing import cast

from fastapi import Depends
from risetkit_agent import EvidenceGroundedQA
from risetkit_core.application import QAService
from risetkit_core.config import get_settings
from risetkit_core.ports.providers import LLMProvider
from risetkit_providers.demo import DemoProvider
from risetkit_providers.gemini import GeminiProvider
from risetkit_providers.openai_compatible import OpenAICompatibleProvider
from sqlalchemy.orm import Session

from risetkit_api.db import get_session
from risetkit_api.repositories import (
    SqlAnswerRepository,
    SqlDocumentRepository,
    SqlEvidenceRepository,
)


def get_provider() -> LLMProvider | None:
    settings = get_settings()
    if settings.llm_provider == "demo":
        # Offline demo: no key, no network. Every response is marked as demo.
        return cast(LLMProvider, DemoProvider())
    key = settings.llm_api_key
    if not key:
        return None
    if settings.llm_provider == "gemini":
        return cast(
            LLMProvider,
            GeminiProvider(api_key=key, base_url=settings.llm_base_url),
        )
    return cast(
        LLMProvider,
        OpenAICompatibleProvider(api_key=key, base_url=settings.llm_base_url),
    )


def get_qa_service(
    session: Session = Depends(get_session),
) -> QAService | None:
    provider = get_provider()
    if provider is None:
        return None
    settings = get_settings()
    return QAService(
        documents=SqlDocumentRepository(session),
        evidence=SqlEvidenceRepository(session),
        answers=SqlAnswerRepository(session),
        runner=EvidenceGroundedQA(provider),
        model=settings.llm_model or "gpt-4o-mini",
    )
