import asyncio
from datetime import date
from pathlib import Path
from unittest.mock import AsyncMock, Mock, call

import pytest

from support_agent.evaluation.judge import GenerationJudge
from support_agent.evaluation.runner import (
    run_generation_evaluation,
    run_retrieval_evaluation,
)
from support_agent.evaluation.schemas import (
    GenerationEvaluationDataset,
    GenerationEvaluationQuestion,
    GenerationJudgeResult,
    JudgeMetricResult,
    RetrievalEvaluationDataset,
    RetrievalEvaluationQuestion,
)
from support_agent.llm.citations import CitedSource
from support_agent.rag.embeddings import EmbeddingService
from support_agent.rag.schemas import (
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
)
from support_agent.rag.search import (
    InMemorySemanticSearch,
    SearchResult,
)
from support_agent.services.rag_answer import (
    RagAnswer,
    RagAnswerService,
)


def _make_chunk(chunk_id: str) -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id=chunk_id,
        document_id="test-document",
        source_id="test-source",
        language=DocumentLanguage.ENGLISH,
        category=DocumentCategory.POLICY,
        document_title="Test document",
        section_title="Test section",
        chunk_index=0,
        version="1.0",
        updated_at=date(2026, 12, 1),
        content=f"Content for {chunk_id}",
        source_path=Path("test-document.md"),
    )


def test_run_retrieval_evaluation_builds_report() -> None:
    correct_first = _make_chunk("policy-en:0")
    correct_second = _make_chunk("policy-en:1")
    wrong = _make_chunk("policy-en:2")

    dataset = RetrievalEvaluationDataset(
        version="1.0",
        questions=[
            RetrievalEvaluationQuestion(
                question_id="question-1",
                language=DocumentLanguage.ENGLISH,
                query="First question",
                relevant_chunk_ids=[correct_first.chunk_id],
            ),
            RetrievalEvaluationQuestion(
                question_id="question-2",
                language=DocumentLanguage.ENGLISH,
                query="Second question",
                relevant_chunk_ids=[correct_second.chunk_id],
            ),
        ],
    )

    search_engine = Mock(spec=InMemorySemanticSearch)

    chunks = [
        correct_first,
        correct_second,
        wrong,
    ]
    search_engine.search.side_effect = [
        [
            SearchResult(chunk=correct_first, score=0.9),
            SearchResult(chunk=wrong, score=0.8),
        ],
        [
            SearchResult(chunk=wrong, score=0.9),
            SearchResult(chunk=correct_second, score=0.8),
        ],
    ]

    report = run_retrieval_evaluation(
        search_engine=search_engine,
        dataset=dataset,
        chunks=chunks,
        k=2,
    )

    assert report.k == 2
    assert report.mean_recall_at_k == pytest.approx(1.0)
    assert report.mrr_at_k == pytest.approx(0.75)
    assert report.hit_rate_at_k == pytest.approx(1.0)
    assert len(report.question_results) == 2

    assert report.question_results[0].retrieved_chunk_ids == [
        "policy-en:0",
        "policy-en:2",
    ]
    assert report.question_results[1].retrieved_chunk_ids == [
        "policy-en:2",
        "policy-en:1",
    ]

    search_engine.search.assert_has_calls(
        [
            call(
                query="First question",
                limit=2,
                language=DocumentLanguage.ENGLISH,
            ),
            call(
                query="Second question",
                limit=2,
                language=DocumentLanguage.ENGLISH,
            ),
        ]
    )


def test_run_retrieval_evaluation_rejects_non_positive_k() -> None:
    search_engine = Mock(spec=InMemorySemanticSearch)
    dataset = Mock(spec=RetrievalEvaluationDataset)

    with pytest.raises(
        ValueError,
        match="K must be greater than zero",
    ):
        run_retrieval_evaluation(
            search_engine=search_engine,
            dataset=dataset,
            chunks=[],
            k=0,
        )

    search_engine.search.assert_not_called()


def test_run_generation_evaluation_builds_report() -> None:
    correct_chunk = _make_chunk("policy-en:0")
    wrong_chunk = _make_chunk("policy-en:1")

    dataset = GenerationEvaluationDataset(
        version="1.0",
        questions=[
            GenerationEvaluationQuestion(
                question_id="question-1",
                language=DocumentLanguage.ENGLISH,
                query="Can I return this product?",
                relevant_chunk_ids=[correct_chunk.chunk_id],
                reference_answer="The product can be returned.",
            )
        ],
    )

    answer_service = Mock(spec=RagAnswerService)
    answer_service.answer = AsyncMock(
        return_value=RagAnswer(
            answer=("The product can be returned [Source 1] [Source 2]."),
            sources=(
                CitedSource(
                    position=1,
                    chunk=correct_chunk,
                ),
                CitedSource(
                    position=2,
                    chunk=wrong_chunk,
                ),
            ),
        )
    )

    embedding_service = Mock(spec=EmbeddingService)
    embedding_service.embed_query.side_effect = [
        [1.0, 0.0],
        [1.0, 0.0],
    ]

    judge = Mock(spec=GenerationJudge)
    judge.evaluate = AsyncMock(
        return_value=GenerationJudgeResult(
            faithfulness=JudgeMetricResult(
                score=1.0,
                reason="All claims are supported.",
            ),
            completeness=JudgeMetricResult(
                score=0.5,
                reason="An important fact is missing.",
            ),
            answer_relevance=JudgeMetricResult(
                score=0.75,
                reason="The answer contains repetition.",
            ),
            language_correctness=JudgeMetricResult(
                score=1.0,
                reason="The language is correct.",
            ),
        )
    )

    report = asyncio.run(
        run_generation_evaluation(
            answer_service=answer_service,
            embedding_service=embedding_service,
            dataset=dataset,
            judge=judge,
        )
    )

    assert report.mean_citation_precision == pytest.approx(0.5)
    assert report.mean_citation_recall == pytest.approx(1.0)
    assert report.mean_semantic_similarity == pytest.approx(1.0)
    assert report.mean_latency_seconds >= 0.0
    assert len(report.question_results) == 1
    assert report.mean_faithfulness_score == pytest.approx(1.0)
    assert report.mean_completeness_score == pytest.approx(0.5)
    assert report.mean_answer_relevance_score == pytest.approx(0.75)
    assert report.mean_language_correctness_score == pytest.approx(1.0)

    result = report.question_results[0]

    assert result.question_id == "question-1"
    assert result.cited_chunk_ids == [
        "policy-en:0",
        "policy-en:1",
    ]
    assert result.generated_answer == (
        "The product can be returned [Source 1] [Source 2]."
    )

    answer_service.answer.assert_awaited_once_with(
        question="Can I return this product?",
        language=DocumentLanguage.ENGLISH,
    )

    judge.evaluate.assert_awaited_once()
