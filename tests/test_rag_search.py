from datetime import date
from pathlib import Path
from unittest.mock import Mock

from support_agent.rag.embeddings import EmbeddingService
from support_agent.rag.schemas import (
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
)
from support_agent.rag.search import InMemorySemanticSearch


def _make_chunk(
    chunk_id: str,
    language: DocumentLanguage,
) -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id=chunk_id,
        document_id=f"document-{chunk_id}",
        source_id=f"source-{chunk_id}",
        language=language,
        category=DocumentCategory.POLICY,
        document_title="Test document",
        section_title="Test section",
        chunk_index=0,
        version="1.0",
        updated_at=date(2026, 11, 28),
        content=f"Content for {chunk_id}",
        source_path=Path(f"{chunk_id}.md"),
    )


def test_search_filters_results_by_language() -> None:
    english_best = _make_chunk(
        chunk_id="english-best",
        language=DocumentLanguage.ENGLISH,
    )
    english_second = _make_chunk(
        chunk_id="english-second",
        language=DocumentLanguage.ENGLISH,
    )
    bulgarian = _make_chunk(
        chunk_id="bulgarian",
        language=DocumentLanguage.BULGARIAN,
    )

    embedding_service = Mock(spec=EmbeddingService)
    embedding_service.embed_chunks.return_value = [
        [1.0, 0.0],
        [0.0, 1.0],
        [1.0, 0.0],
    ]
    embedding_service.embed_query.return_value = [1.0, 0.0]

    search_engine = InMemorySemanticSearch(
        chunks=[english_best, english_second, bulgarian],
        embedding_service=embedding_service,
    )

    results = search_engine.search(
        query="test query",
        language=DocumentLanguage.ENGLISH,
    )

    assert [result.chunk.chunk_id for result in results] == [
        "english-best",
        "english-second",
    ]
    assert all(result.chunk.language is DocumentLanguage.ENGLISH for result in results)


def test_search_skips_embedding_when_language_has_no_chunks() -> None:
    english_chunk = _make_chunk(
        chunk_id="english",
        language=DocumentLanguage.ENGLISH,
    )

    embedding_service = Mock(spec=EmbeddingService)
    embedding_service.embed_chunks.return_value = [[1.0, 0.0]]
    embedding_service.embed_query.return_value = [1.0, 0.0]

    search_engine = InMemorySemanticSearch(
        chunks=[english_chunk],
        embedding_service=embedding_service,
    )

    results = search_engine.search(
        query="тестов въпрос",
        language=DocumentLanguage.BULGARIAN,
    )

    assert results == []
    embedding_service.embed_query.assert_not_called()
