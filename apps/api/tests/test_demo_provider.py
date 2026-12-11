"""Tests for the offline demo provider (no key, no network)."""

from __future__ import annotations

from uuid import uuid4

from pydantic import BaseModel
from risetkit_agent.schemas.answer import AnswerSchema
from risetkit_agent.schemas.matrix import MatrixSchema
from risetkit_providers.demo import DemoProvider


def _generate(prompt: str, schema: type[BaseModel]) -> BaseModel:
    return DemoProvider().generate_structured(
        model="demo",
        system_prompt="system",
        user_prompt=prompt,
        response_schema=schema,
    )


def test_demo_answer_uses_only_prompt_evidence() -> None:
    evidence_id = str(uuid4())
    prompt = (
        "Question: What was the method?\n\n"
        "Available passages (evidence IDs are server-issued):\n"
        f"[{evidence_id}] page 2: quasi-experimental design with 120 students"
    )
    result = _generate(prompt, AnswerSchema)
    assert isinstance(result, AnswerSchema)
    assert result.abstained is False
    assert result.claims[0].evidence_ids == [evidence_id]
    assert "quasi-experimental design" in result.claims[0].text
    assert any("demo" in item.lower() for item in result.limitations)


def test_demo_answer_without_passages_abstains() -> None:
    result = _generate("Question: anything?", AnswerSchema)
    assert isinstance(result, AnswerSchema)
    assert result.abstained is True
    assert result.claims == []


def test_demo_matrix_uses_only_prompt_evidence() -> None:
    evidence_id = str(uuid4())
    source_id = str(uuid4())
    prompt = (
        "Extract these fields for every source: objective, method, sample, "
        "data, findings, limitations.\n\n"
        f"Source {source_id} (study, document):\n"
        f"[{evidence_id}] p1: quasi-experimental with 120 students"
    )
    result = _generate(prompt, MatrixSchema)
    assert isinstance(result, MatrixSchema)
    assert len(result.rows) == 1
    row = result.rows[0]
    assert row.source_id == source_id
    assert row.evidence_ids["findings"] == [evidence_id]
    assert row.method == "Not found in source"


def test_demo_provider_name() -> None:
    assert DemoProvider().name == "demo"
