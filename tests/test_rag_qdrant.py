from datetime import date
from pathlib import Path

from support_agent.rag.qdrant import (
    EMBEDDING_DIMENSION,
    build_qdrant_point,
    parse_knowledge_chunk_payload,
)
from support_agent.rag.schemas import (
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
)


def _make_chunk() -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id="shipping-policy-en:3",
        document_id="shipping-policy-en",
        source_id="shipping",
        language=DocumentLanguage.ENGLISH,
        category=DocumentCategory.POLICY,
        document_title="Shipping and delivery",
        section_title="Order tracking",
        chunk_index=3,
        version="1.0",
        updated_at=date(2026, 11, 28),
        content="A tracking number is sent after dispatch.",
        source_path=Path("knowledge_base/policies/shipping.en.md"),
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
    assert parse_knowledge_chunk_payload(point.payload) == chunk

    repeated_point = build_qdrant_point(
        chunk=chunk,
        vector=vector,
    )

    assert repeated_point.id == point.id
