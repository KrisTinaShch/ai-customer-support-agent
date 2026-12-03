from collections.abc import Sequence
from uuid import NAMESPACE_URL, uuid5

from qdrant_client import QdrantClient, models

from support_agent.core.config import Settings
from support_agent.rag.schemas import KnowledgeChunk

EMBEDDING_DIMENSION = 384
BM25_FIELD_NAME = "search_text"


def create_qdrant_client() -> QdrantClient:
    settings = Settings()

    return QdrantClient(url=settings.qdrant_url)


def ensure_language_payload_index(
    client: QdrantClient,
    collection_name: str,
) -> None:
    collection_info = client.get_collection(collection_name)
    payload_schema = collection_info.payload_schema or {}

    if "language" in payload_schema:
        return

    client.create_payload_index(
        collection_name=collection_name,
        field_name="language",
        field_schema=models.PayloadSchemaType.KEYWORD,
        wait=True,
    )


def ensure_bm25_payload_index(
    client: QdrantClient,
    collection_name: str,
) -> None:
    collection_info = client.get_collection(collection_name)
    payload_schema = collection_info.payload_schema or {}

    if BM25_FIELD_NAME in payload_schema:
        return

    client.create_payload_index(
        collection_name=collection_name,
        field_name=BM25_FIELD_NAME,
        field_schema=models.TextIndexParams(
            type=models.TextIndexType.TEXT,
            tokenizer=models.TokenizerType.MULTILINGUAL,
            lowercase=True,
            scoring=True,
        ),
        wait=True,
    )


def ensure_knowledge_collection(client: QdrantClient) -> None:
    settings = Settings()
    collection_name = settings.qdrant_collection_name

    if not client.collection_exists(collection_name):
        client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=EMBEDDING_DIMENSION,
                distance=models.Distance.COSINE,
            ),
        )

    ensure_language_payload_index(
        client=client,
        collection_name=collection_name,
    )

    ensure_bm25_payload_index(
        client=client,
        collection_name=collection_name,
    )


def build_search_text(chunk: KnowledgeChunk) -> str:
    parts = [chunk.document_title]

    if chunk.section_title:
        parts.append(chunk.section_title)

    parts.append(chunk.content)

    return "\n\n".join(parts)


def build_qdrant_point(
    chunk: KnowledgeChunk,
    vector: Sequence[float],
) -> models.PointStruct:
    if len(vector) != EMBEDDING_DIMENSION:
        raise ValueError(
            f"Vector must contain {EMBEDDING_DIMENSION} values, "
            f"but received {len(vector)}."
        )
    point_id = str(uuid5(NAMESPACE_URL, chunk.chunk_id))
    return models.PointStruct(
        id=point_id,
        vector=list(vector),
        payload={
            "chunk_id": chunk.chunk_id,
            "document_id": chunk.document_id,
            "source_id": chunk.source_id,
            "language": chunk.language.value,
            "category": chunk.category.value,
            "document_title": chunk.document_title,
            "section_title": chunk.section_title,
            BM25_FIELD_NAME: build_search_text(chunk),
            "chunk_index": chunk.chunk_index,
            "version": chunk.version,
            "updated_at": chunk.updated_at.isoformat(),
            "content": chunk.content,
            "source_path": str(chunk.source_path),
        },
    )


def upsert_knowledge_chunks(
    client: QdrantClient,
    chunks: Sequence[KnowledgeChunk],
    vectors: Sequence[Sequence[float]],
) -> int:

    if len(chunks) != len(vectors):
        raise ValueError("The number of chunks must match the number of vectors.")

    if not chunks:
        return 0

    ensure_knowledge_collection(client)

    points = [
        build_qdrant_point(chunk, vector)
        for chunk, vector in zip(chunks, vectors, strict=True)
    ]

    settings = Settings()

    client.upsert(
        collection_name=settings.qdrant_collection_name,
        points=points,
        wait=True,
    )

    return len(points)


def parse_knowledge_chunk_payload(
    payload: dict[str, object] | None,
) -> KnowledgeChunk:
    if payload is None:
        raise ValueError("Qdrant point does not contain a payload.")

    return KnowledgeChunk.model_validate(payload)
