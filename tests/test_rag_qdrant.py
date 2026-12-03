from datetime import date
from pathlib import Path
from unittest.mock import Mock

from qdrant_client import QdrantClient, models

from support_agent.rag.embeddings import EmbeddingService
from support_agent.rag.qdrant import (
    BM25_FIELD_NAME,
    EMBEDDING_DIMENSION,
    build_qdrant_point,
    ensure_bm25_payload_index,
    parse_knowledge_chunk_payload,
)
from support_agent.rag.schemas import (
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
)
from support_agent.rag.search import (
    QdrantBM25Search,
    QdrantHybridSearch,
    QdrantSemanticSearch,
)


def _make_chunk(
    chunk_id: str = "shipping-policy-en:3",
    language: DocumentLanguage = DocumentLanguage.ENGLISH,
) -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id=chunk_id,
        document_id=f"document-{chunk_id}",
        source_id=f"source-{chunk_id}",
        language=language,
        category=DocumentCategory.POLICY,
        document_title="Test document",
        section_title="Test section",
        chunk_index=3,
        version="1.0",
        updated_at=date(2026, 11, 28),
        content=f"Content for {chunk_id}",
        source_path=Path(f"{chunk_id}.md"),
    )


def test_qdrant_point_payload_round_trip() -> None:
    chunk = _make_chunk()
    vector = [0.0] * EMBEDDING_DIMENSION

    point = build_qdrant_point(
        chunk=chunk,
        vector=vector,
    )

    assert point.vector == vector
    assert point.payload is not None
    assert point.payload[BM25_FIELD_NAME] == (
        "Test document\n\nTest section\n\nContent for shipping-policy-en:3"
    )
    assert parse_knowledge_chunk_payload(point.payload) == chunk

    repeated_point = build_qdrant_point(
        chunk=chunk,
        vector=vector,
    )

    assert repeated_point.id == point.id


def test_qdrant_search_uses_language_filter() -> None:
    chunk = _make_chunk(
        chunk_id="bulgarian-result",
        language=DocumentLanguage.BULGARIAN,
    )
    query_vector = [1.0, 0.0]

    embedding_service = Mock(spec=EmbeddingService)
    embedding_service.embed_query.return_value = query_vector

    point = Mock(
        payload=chunk.model_dump(mode="json"),
        score=0.93,
    )

    client = Mock(spec=QdrantClient)
    client.query_points.return_value = Mock(points=[point])

    search_engine = QdrantSemanticSearch(
        client=client,
        embedding_service=embedding_service,
        collection_name="test-collection",
    )

    results = search_engine.search(
        query="тестов въпрос",
        limit=3,
        language=DocumentLanguage.BULGARIAN,
    )

    assert results[0].chunk == chunk
    assert results[0].score == 0.93

    embedding_service.embed_query.assert_called_once_with("тестов въпрос")

    query_arguments = client.query_points.call_args.kwargs

    assert query_arguments["collection_name"] == "test-collection"
    assert query_arguments["query"] == query_vector
    assert query_arguments["with_payload"] is True
    assert query_arguments["limit"] == 3

    query_filter = query_arguments["query_filter"]

    assert query_filter.must is not None

    language_condition = query_filter.must[0]

    assert isinstance(language_condition, models.FieldCondition)
    assert language_condition.key == "language"
    assert language_condition.match == models.MatchValue(value="bg")


def test_bm25_payload_index_is_created_when_missing() -> None:
    client = Mock(spec=QdrantClient)
    client.get_collection.return_value = Mock(payload_schema={})

    ensure_bm25_payload_index(
        client=client,
        collection_name="test-collection",
    )

    client.create_payload_index.assert_called_once()

    arguments = client.create_payload_index.call_args.kwargs

    assert arguments["collection_name"] == "test-collection"
    assert arguments["field_name"] == BM25_FIELD_NAME
    assert arguments["wait"] is True

    index_params = arguments["field_schema"]

    assert index_params.type is models.TextIndexType.TEXT
    assert index_params.tokenizer is models.TokenizerType.MULTILINGUAL
    assert index_params.lowercase is True
    assert index_params.scoring is True


def test_existing_bm25_payload_index_is_not_created_again() -> None:
    client = Mock(spec=QdrantClient)
    client.get_collection.return_value = Mock(
        payload_schema={
            BM25_FIELD_NAME: Mock(),
        }
    )

    ensure_bm25_payload_index(
        client=client,
        collection_name="test-collection",
    )

    client.create_payload_index.assert_not_called()


def test_qdrant_bm25_search_uses_text_query() -> None:
    chunk = _make_chunk(
        chunk_id="damaged-product-policy",
        language=DocumentLanguage.ENGLISH,
    )

    point = Mock(
        payload=chunk.model_dump(mode="json"),
        score=4.75,
    )

    client = Mock(spec=QdrantClient)
    client.query_points.return_value = Mock(points=[point])

    search_engine = QdrantBM25Search(
        client=client,
        collection_name="test-collection",
    )

    results = search_engine.search(
        query=" damaged product within 48 hours ",
        limit=3,
        language=DocumentLanguage.ENGLISH,
    )

    assert results[0].chunk == chunk
    assert results[0].score == 4.75

    arguments = client.query_points.call_args.kwargs

    assert arguments["collection_name"] == "test-collection"
    assert arguments["query"] == models.TextQuery(
        text="damaged product within 48 hours"
    )
    assert arguments["using"] == BM25_FIELD_NAME
    assert arguments["with_payload"] is True
    assert arguments["limit"] == 3

    query_filter = arguments["query_filter"]

    assert query_filter.must is not None

    language_condition = query_filter.must[0]

    assert isinstance(language_condition, models.FieldCondition)
    assert language_condition.key == "language"
    assert language_condition.match == models.MatchValue(value="en")


def test_qdrant_hybrid_search_combines_vector_and_bm25() -> None:
    chunk = _make_chunk(
        chunk_id="hybrid-result",
        language=DocumentLanguage.BULGARIAN,
    )
    query_vector = [0.25, 0.75]

    embedding_service = Mock(spec=EmbeddingService)
    embedding_service.embed_query.return_value = query_vector

    point = Mock(
        payload=chunk.model_dump(mode="json"),
        score=0.83,
    )

    client = Mock(spec=QdrantClient)
    client.query_points.return_value = Mock(points=[point])

    search_engine = QdrantHybridSearch(
        client=client,
        embedding_service=embedding_service,
        collection_name="test-collection",
        candidate_limit=10,
        vector_weight=1.5,
        bm25_weight=1.0,
    )

    results = search_engine.search(
        query=" повреден продукт 48 часа ",
        limit=3,
        language=DocumentLanguage.BULGARIAN,
    )

    assert results[0].chunk == chunk
    assert results[0].score == 0.83

    embedding_service.embed_query.assert_called_once_with("повреден продукт 48 часа")

    arguments = client.query_points.call_args.kwargs

    assert arguments["collection_name"] == "test-collection"
    assert arguments["with_payload"] is True
    assert arguments["limit"] == 3
    assert isinstance(arguments["query"], models.RrfQuery)
    assert arguments["query"].rrf.weights == [1.5, 1.0]

    prefetches = arguments["prefetch"]

    assert len(prefetches) == 2

    vector_prefetch = prefetches[0]
    bm25_prefetch = prefetches[1]

    assert vector_prefetch.query == query_vector
    assert vector_prefetch.using is None
    assert vector_prefetch.limit == 10

    assert bm25_prefetch.query == models.TextQuery(text="повреден продукт 48 часа")
    assert bm25_prefetch.using == BM25_FIELD_NAME
    assert bm25_prefetch.limit == 10

    assert vector_prefetch.filter == bm25_prefetch.filter
    assert vector_prefetch.filter is not None
    assert vector_prefetch.filter.must is not None

    language_condition = vector_prefetch.filter.must[0]

    assert isinstance(language_condition, models.FieldCondition)
    assert language_condition.key == "language"
    assert language_condition.match == models.MatchValue(value="bg")
