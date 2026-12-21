import asyncio
from datetime import date
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest

from support_agent.llm.fact_extraction import FactExtractor
from support_agent.llm.prompts import (
    SYSTEM_PROMPT,
    EmptyContextError,
    build_answer_from_plan_prompt,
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
from support_agent.rag.search import (
    SearchResult,
    SemanticSearch,
)
from support_agent.services.rag_answer import (
    AnswerGenerator,
    RagAnswerService,
)


def _make_chunk() -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id="shipping-policy-bg:4",
        document_id="shipping-policy-bg",
        source_id="shipping-policy",
        language=DocumentLanguage.BULGARIAN,
        category=DocumentCategory.POLICY,
        document_title="Доставка и проследяване",
        section_title="Промяна на адреса за доставка",
        chunk_index=4,
        version="1.0",
        updated_at=date(2026, 12, 1),
        content=(
            "Адресът не може да бъде променен, "
            "след като поръчката е предадена на куриера."
        ),
        source_path=Path("shipping.bg.md"),
    )


def _make_plan() -> AnswerPlan:
    return AnswerPlan(
        has_sufficient_context=True,
        facts=[
            ExtractedFact(
                text=(
                    "Адресът не може да бъде променен, "
                    "след като поръчката е предадена на куриера."
                ),
                source_position=1,
            )
        ],
    )


def _make_fact_extractor(
    plan: AnswerPlan,
) -> Mock:
    fact_extractor = Mock(spec=FactExtractor)
    fact_extractor.extract = AsyncMock(return_value=plan)
    return fact_extractor


def test_answer_searches_builds_prompt_and_generates_answer() -> None:
    chunk = _make_chunk()
    plan = _make_plan()

    search_engine = Mock(spec=SemanticSearch)
    search_engine.search.return_value = [
        SearchResult(
            chunk=chunk,
            score=0.98,
        )
    ]

    answer_generator = Mock(spec=AnswerGenerator)
    answer_generator.generate = AsyncMock(
        return_value=("Адресът не може да бъде променен след изпращането. [Source 1]")
    )
    fact_extractor = _make_fact_extractor(plan)

    service = RagAnswerService(
        search_engine=search_engine,
        fact_extractor=fact_extractor,
        answer_generator=answer_generator,
    )

    result = asyncio.run(
        service.answer(
            question="  Мога ли да променя адреса?  ",
            language=DocumentLanguage.BULGARIAN,
        )
    )

    search_engine.search.assert_called_once_with(
        query="Мога ли да променя адреса?",
        limit=3,
        language=DocumentLanguage.BULGARIAN,
    )

    fact_extractor.extract.assert_awaited_once_with(
        question="Мога ли да променя адреса?",
        chunks=(chunk,),
    )

    answer_generator.generate.assert_awaited_once()

    generate_call = answer_generator.generate.await_args
    assert generate_call.kwargs["system_prompt"] == SYSTEM_PROMPT
    assert generate_call.kwargs["user_prompt"] == build_answer_from_plan_prompt(
        question="Мога ли да променя адреса?",
        plan=plan,
    )

    assert result.answer.endswith("[Source 1]")
    assert len(result.sources) == 1
    assert result.sources[0].position == 1
    assert result.sources[0].chunk is chunk


def test_answer_rejects_empty_question_before_search() -> None:
    search_engine = Mock(spec=SemanticSearch)
    fact_extractor = _make_fact_extractor(_make_plan())
    answer_generator = Mock(spec=AnswerGenerator)
    answer_generator.generate = AsyncMock()

    service = RagAnswerService(
        search_engine=search_engine,
        fact_extractor=fact_extractor,
        answer_generator=answer_generator,
    )

    with pytest.raises(
        ValueError,
        match="Question must not be empty.",
    ):
        asyncio.run(
            service.answer(
                question="   ",
                language=DocumentLanguage.ENGLISH,
            )
        )

    search_engine.search.assert_not_called()
    fact_extractor.extract.assert_not_awaited()
    answer_generator.generate.assert_not_awaited()


def test_answer_rejects_empty_search_results() -> None:
    search_engine = Mock(spec=SemanticSearch)
    search_engine.search.return_value = []

    fact_extractor = _make_fact_extractor(_make_plan())
    answer_generator = Mock(spec=AnswerGenerator)
    answer_generator.generate = AsyncMock()

    service = RagAnswerService(
        search_engine=search_engine,
        fact_extractor=fact_extractor,
        answer_generator=answer_generator,
    )

    with pytest.raises(
        EmptyContextError,
        match="At least one knowledge chunk is required.",
    ):
        asyncio.run(
            service.answer(
                question="What is the return period?",
                language=DocumentLanguage.ENGLISH,
            )
        )

    fact_extractor.extract.assert_not_awaited()
    answer_generator.generate.assert_not_awaited()


def test_service_rejects_invalid_result_limit() -> None:
    with pytest.raises(
        ValueError,
        match="Result limit must be at least 1.",
    ):
        RagAnswerService(
            search_engine=Mock(spec=SemanticSearch),
            fact_extractor=Mock(spec=FactExtractor),
            answer_generator=Mock(spec=AnswerGenerator),
            result_limit=0,
        )


def test_answer_retries_generation_after_invalid_citation() -> None:
    chunk = _make_chunk()
    plan = _make_plan()

    search_engine = Mock(spec=SemanticSearch)
    search_engine.search.return_value = [
        SearchResult(
            chunk=chunk,
            score=0.98,
        )
    ]

    answer_generator = Mock(spec=AnswerGenerator)
    answer_generator.generate = AsyncMock(
        side_effect=[
            "Невалидна връзка. [Source -1]",
            "Адресът не може да бъде променен. [Source 1]",
        ]
    )

    service = RagAnswerService(
        search_engine=search_engine,
        fact_extractor=_make_fact_extractor(plan),
        answer_generator=answer_generator,
    )

    result = asyncio.run(
        service.answer(
            question="Мога ли да променя адреса?",
            language=DocumentLanguage.BULGARIAN,
        )
    )

    assert answer_generator.generate.await_count == 2
    retry_call = answer_generator.generate.await_args_list[1]
    assert "Citation correction:" in retry_call.kwargs["user_prompt"]
    assert "Allowed citation labels: [Source 1]." in retry_call.kwargs["user_prompt"]
    assert result.answer.endswith("[Source 1]")
    assert result.sources[0].position == 1


def test_answer_expands_context_when_first_chunk_is_insufficient() -> None:
    first_chunk = _make_chunk()
    second_chunk = first_chunk.model_copy(
        update={
            "chunk_id": "shipping-policy-bg:5",
            "chunk_index": 5,
        }
    )

    search_engine = Mock(spec=SemanticSearch)
    search_engine.search.return_value = [
        SearchResult(chunk=first_chunk, score=0.98),
        SearchResult(chunk=second_chunk, score=0.91),
    ]

    insufficient_plan = AnswerPlan(
        has_sufficient_context=False,
        facts=[],
    )
    sufficient_plan = AnswerPlan(
        has_sufficient_context=True,
        facts=[
            ExtractedFact(
                text="Допълнителният източник съдържа отговора.",
                source_position=2,
            )
        ],
    )

    fact_extractor = Mock(spec=FactExtractor)
    fact_extractor.extract = AsyncMock(side_effect=[insufficient_plan, sufficient_plan])
    answer_generator = Mock(spec=AnswerGenerator)
    answer_generator.generate = AsyncMock(
        return_value="Отговорът е в допълнителния източник. [Source 2]"
    )

    service = RagAnswerService(
        search_engine=search_engine,
        fact_extractor=fact_extractor,
        answer_generator=answer_generator,
    )

    result = asyncio.run(
        service.answer(
            question="Къде е отговорът?",
            language=DocumentLanguage.BULGARIAN,
        )
    )

    assert fact_extractor.extract.await_count == 2
    assert fact_extractor.extract.await_args_list[0].kwargs["chunks"] == (first_chunk,)
    assert fact_extractor.extract.await_args_list[1].kwargs["chunks"] == (
        first_chunk,
        second_chunk,
    )
    assert result.sources[0].position == 2
