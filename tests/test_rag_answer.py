import asyncio
from datetime import date
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest

from support_agent.llm.prompts import (
    EmptyContextError,
    SYSTEM_PROMPT,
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


def test_answer_searches_builds_prompt_and_generates_answer() -> None:
    chunk = _make_chunk()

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

    service = RagAnswerService(
        search_engine=search_engine,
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

    answer_generator.generate.assert_awaited_once()

    generate_call = answer_generator.generate.await_args
    assert generate_call.kwargs["system_prompt"] == SYSTEM_PROMPT
    assert "[Source 1]" in generate_call.kwargs["user_prompt"]
    assert chunk.content in generate_call.kwargs["user_prompt"]
    assert (
        "Question:\nМога ли да променя адреса?" in generate_call.kwargs["user_prompt"]
    )

    assert result.answer.endswith("[Source 1]")
    assert len(result.sources) == 1
    assert result.sources[0].position == 1
    assert result.sources[0].chunk is chunk


def test_answer_rejects_empty_question_before_search() -> None:
    search_engine = Mock(spec=SemanticSearch)
    answer_generator = Mock(spec=AnswerGenerator)
    answer_generator.generate = AsyncMock()

    service = RagAnswerService(
        search_engine=search_engine,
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
    answer_generator.generate.assert_not_awaited()


def test_answer_rejects_empty_search_results() -> None:
    search_engine = Mock(spec=SemanticSearch)
    search_engine.search.return_value = []

    answer_generator = Mock(spec=AnswerGenerator)
    answer_generator.generate = AsyncMock()

    service = RagAnswerService(
        search_engine=search_engine,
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

    answer_generator.generate.assert_not_awaited()


def test_service_rejects_invalid_result_limit() -> None:
    with pytest.raises(
        ValueError,
        match="Result limit must be at least 1.",
    ):
        RagAnswerService(
            search_engine=Mock(spec=SemanticSearch),
            answer_generator=Mock(spec=AnswerGenerator),
            result_limit=0,
        )
