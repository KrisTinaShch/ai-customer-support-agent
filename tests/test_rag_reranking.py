from datetime import date
from pathlib import Path
from unittest.mock import Mock

from sentence_transformers import CrossEncoder

from support_agent.rag.reranking import CrossEncoderReranker
from support_agent.rag.schemas import (
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
)
from support_agent.rag.search import SearchResult


def make_search_result(
    chunk_id: str,
    section_title: str,
    content: str,
    score: float,
) -> SearchResult:
    chunk = KnowledgeChunk(
        chunk_id=chunk_id,
        document_id="returns-policy-en",
        source_id="returns-policy",
        language=DocumentLanguage.ENGLISH,
        category=DocumentCategory.POLICY,
        document_title="Returns and refunds",
        section_title=section_title,
        chunk_index=0,
        version="1.0",
        updated_at=date(2026, 12, 1),
        content=content,
        source_path=Path("knowledge_base/en/returns.md"),
    )

    return SearchResult(chunk=chunk, score=score)


def test_cross_encoder_reranker_sorts_results_by_new_score() -> None:
    general_result = make_search_result(
        chunk_id="general-returns",
        section_title="Return eligibility",
        content="Unused products can be returned within 14 days.",
        score=0.95,
    )
    damaged_result = make_search_result(
        chunk_id="damaged-products",
        section_title="Damaged products",
        content="Contact customer support within 48 hours.",
        score=0.80,
    )

    model = Mock(spec=CrossEncoder)
    model.predict.return_value = [0.20, 0.90]

    reranker = CrossEncoderReranker(model=model)

    results = reranker.rerank(
        query="What should I do with a damaged product?",
        results=[general_result, damaged_result],
        limit=2,
    )

    assert [result.chunk.chunk_id for result in results] == [
        "damaged-products",
        "general-returns",
    ]
    assert [result.score for result in results] == [0.90, 0.20]

    model.predict.assert_called_once_with(
        [
            (
                "What should I do with a damaged product?",
                (
                    "Returns and refunds\n\n"
                    "Return eligibility\n\n"
                    "Unused products can be returned within 14 days."
                ),
            ),
            (
                "What should I do with a damaged product?",
                (
                    "Returns and refunds\n\n"
                    "Damaged products\n\n"
                    "Contact customer support within 48 hours."
                ),
            ),
        ],
        show_progress_bar=False,
    )
