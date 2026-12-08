import asyncio
from datetime import date
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest

from support_agent.llm.client import InvalidStructuredResponseError
from support_agent.llm.fact_extraction import (
    FactExtractor,
    StructuredGenerator,
)
from support_agent.llm.prompts import (
    FACT_EXTRACTION_SYSTEM_PROMPT,
    build_rag_user_prompt,
)
from support_agent.llm.schemas import (
    AnswerPlan,
    ExtractedFact,
)
from support_agent.rag.schemas import (
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
)


def _make_chunk() -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id="warranty-policy-bg:2",
        document_id="warranty-policy-bg",
        source_id="warranty-policy",
        language=DocumentLanguage.BULGARIAN,
        category=DocumentCategory.POLICY,
        document_title="Гаранция и ремонт",
        section_title="Подаване на гаранционна заявка",
        chunk_index=2,
        version="1.0",
        updated_at=date(2026, 11, 27),
        content=(
            "Предоставете номера на поръчката, модела и серийния номер на продукта."
        ),
        source_path=Path("warranty.bg.md"),
    )


def test_extract_returns_answer_plan() -> None:
    chunk = _make_chunk()
    plan = AnswerPlan(
        has_sufficient_context=True,
        facts=[
            ExtractedFact(
                text="Предоставете номера на поръчката.",
                source_position=1,
            )
        ],
    )

    generator = Mock(spec=StructuredGenerator)
    generator.generate_structured = AsyncMock(
        return_value=plan,
    )
    extractor = FactExtractor(generator=generator)

    result = asyncio.run(
        extractor.extract(
            question="Какви данни трябва да предоставя?",
            chunks=[chunk],
        )
    )

    assert result == plan

    expected_user_prompt = build_rag_user_prompt(
        question="Какви данни трябва да предоставя?",
        chunks=[chunk],
    )

    generator.generate_structured.assert_awaited_once_with(
        system_prompt=FACT_EXTRACTION_SYSTEM_PROMPT,
        user_prompt=expected_user_prompt,
        response_model=AnswerPlan,
    )


def test_extract_rejects_source_outside_context() -> None:
    chunk = _make_chunk()
    plan = AnswerPlan(
        has_sufficient_context=True,
        facts=[
            ExtractedFact(
                text="Несъществуващ източник.",
                source_position=2,
            )
        ],
    )

    generator = Mock(spec=StructuredGenerator)
    generator.generate_structured = AsyncMock(
        return_value=plan,
    )
    extractor = FactExtractor(generator=generator)

    with pytest.raises(
        InvalidStructuredResponseError,
        match=r"outside the provided context: \[2\]",
    ):
        asyncio.run(
            extractor.extract(
                question="Какви данни трябва да предоставя?",
                chunks=[chunk],
            )
        )
