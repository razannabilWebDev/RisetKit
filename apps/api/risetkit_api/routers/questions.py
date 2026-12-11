"""Evidence-grounded question routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from risetkit_core.application import QAService

from risetkit_api.dependencies import get_qa_service, get_settings
from risetkit_api.schemas.qa import AnswerOut, ClaimOut, ProviderOut

router = APIRouter(tags=["assistant"])


@router.post("/projects/{project_id}/questions", response_model=AnswerOut)
def ask_question(
    project_id: UUID,
    question: str,
    service: QAService | None = Depends(get_qa_service),
) -> AnswerOut:
    """Answer only from server-issued evidence in this project.

    Provider credentials are server-side only. If no provider is configured,
    AI features stay disabled with a clear error.
    """
    if service is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "LLM provider is not configured. "
                "Set LLM_API_KEY and LLM_MODEL on the server."
            ),
        )
    if not question.strip():
        raise HTTPException(status_code=422, detail="Question must not be empty")
    answer = service.ask(project_id, question)
    return AnswerOut(
        id=answer.id,
        project_id=answer.project_id,
        answer=answer.answer,
        claims=[
            ClaimOut(text=c.text, status=c.status, evidence_ids=c.evidence_ids)
            for c in answer.claims
        ],
        limitations=answer.limitations,
        abstained=answer.abstained,
        provider=answer.provider,
        model=answer.model,
    )


@router.get("/provider", response_model=ProviderOut)
def provider_info() -> ProviderOut:
    """Return non-secret provider metadata for the UI. No keys are exposed."""
    settings = get_settings()
    is_demo = settings.llm_provider == "demo"
    return ProviderOut(
        configured=is_demo or bool(settings.llm_api_key),
        provider=settings.llm_provider,
        model=settings.llm_model or ("demo" if is_demo else ""),
        base_url=settings.llm_base_url or None,
        timeout_seconds=30,
    )
