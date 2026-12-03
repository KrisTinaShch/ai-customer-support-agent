from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from qdrant_client import QdrantClient, models

from support_agent.core.config import Settings
from support_agent.rag.embeddings import EmbeddingService
from support_agent.rag.qdrant import (
    BM25_FIELD_NAME,
    parse_knowledge_chunk_payload,
)
from support_agent.rag.schemas import DocumentLanguage, KnowledgeChunk


@dataclass(frozen=True)
class SearchResult:
    chunk: KnowledgeChunk
    score: float


class SemanticSearch(Protocol):
    def search(
        self,
        query: str,
        limit: int = 3,
        language: DocumentLanguage | None = None,
    ) -> list[SearchResult]: ...


def _build_language_filter(
    language: DocumentLanguage | None,
) -> models.Filter | None:
    if language is None:
        return None

    return models.Filter(
        must=[
            models.FieldCondition(
                key="language",
                match=models.MatchValue(value=language.value),
            )
        ]
    )


class InMemorySemanticSearch:
    def __init__(
        self, chunks: Sequence[KnowledgeChunk], embedding_service: EmbeddingService
    ) -> None:
        self.embedding_service = embedding_service
        self.chunks = list(chunks)
        self.chunk_embeddings = self.embedding_service.embed_chunks(self.chunks)

    def search(
        self, query: str, limit: int = 3, language: DocumentLanguage | None = None
    ) -> list[SearchResult]:
        if limit < 1:
            raise ValueError("Search limit must be at least 1.")

        candidate_pairs = [
            (chunk, chunk_embedding)
            for chunk, chunk_embedding in zip(
                self.chunks,
                self.chunk_embeddings,
                strict=True,
            )
            if language is None or chunk.language is language
        ]

        if not candidate_pairs:
            return []

        query_embedding = self.embedding_service.embed_query(query)

        results = [
            SearchResult(
                chunk=chunk,
                score=self._calculate_similarity(
                    query_embedding,
                    chunk_embedding,
                ),
            )
            for chunk, chunk_embedding in candidate_pairs
        ]
        results.sort(
            key=lambda result: result.score,
            reverse=True,
        )

        return results[:limit]

    @staticmethod
    def _calculate_similarity(
        left: Sequence[float],
        right: Sequence[float],
    ) -> float:
        return sum(
            left_value * right_value
            for left_value, right_value in zip(left, right, strict=True)
        )


class QdrantSemanticSearch:
    def __init__(
        self,
        client: QdrantClient,
        embedding_service: EmbeddingService,
        collection_name: str | None = None,
        candidate_limit: int = 10,
        vector_weight: float = 1.0,
        bm25_weight: float = 1.0,
    ) -> None:
        self.client = client
        self.embedding_service = embedding_service
        self.collection_name = collection_name or Settings().qdrant_collection_name

    def search(
        self,
        query: str,
        limit: int = 3,
        language: DocumentLanguage | None = None,
    ) -> list[SearchResult]:
        if limit < 1:
            raise ValueError("Search limit must be at least 1.")

        query_embedding = self.embedding_service.embed_query(query)

        response = self.client.query_points(
            collection_name=self.collection_name,
            query=query_embedding,
            query_filter=_build_language_filter(language),
            with_payload=True,
            limit=limit,
        )

        return [
            SearchResult(
                chunk=parse_knowledge_chunk_payload(point.payload),
                score=point.score,
            )
            for point in response.points
        ]


class QdrantBM25Search:
    def __init__(
        self,
        client: QdrantClient,
        collection_name: str | None = None,
    ) -> None:
        self.client = client
        self.collection_name = collection_name or Settings().qdrant_collection_name

    def search(
        self,
        query: str,
        limit: int = 3,
        language: DocumentLanguage | None = None,
    ) -> list[SearchResult]:
        cleaned_query = query.strip()

        if not cleaned_query:
            raise ValueError("Query must not be empty.")

        if limit < 1:
            raise ValueError("Search limit must be at least 1.")

        response = self.client.query_points(
            collection_name=self.collection_name,
            query=models.TextQuery(text=cleaned_query),
            using=BM25_FIELD_NAME,
            query_filter=_build_language_filter(language),
            with_payload=True,
            limit=limit,
        )

        return [
            SearchResult(
                chunk=parse_knowledge_chunk_payload(point.payload),
                score=point.score,
            )
            for point in response.points
        ]


class QdrantHybridSearch:
    def __init__(
        self,
        client: QdrantClient,
        embedding_service: EmbeddingService,
        collection_name: str | None = None,
        candidate_limit: int = 10,
        vector_weight: float = 1.0,
        bm25_weight: float = 1.0,
    ) -> None:
        if candidate_limit < 1:
            raise ValueError("Candidate limit must be at least 1.")

        if vector_weight <= 0:
            raise ValueError("Vector weight must be greater than zero.")

        if bm25_weight <= 0:
            raise ValueError("BM25 weight must be greater than zero.")

        self.client = client
        self.embedding_service = embedding_service
        self.collection_name = collection_name or Settings().qdrant_collection_name
        self.candidate_limit = candidate_limit
        self.vector_weight = vector_weight
        self.bm25_weight = bm25_weight

    def search(
        self,
        query: str,
        limit: int = 3,
        language: DocumentLanguage | None = None,
    ) -> list[SearchResult]:
        cleaned_query = query.strip()

        if not cleaned_query:
            raise ValueError("Query must not be empty.")

        if limit < 1:
            raise ValueError("Search limit must be at least 1.")

        query_embedding = self.embedding_service.embed_query(cleaned_query)
        language_filter = _build_language_filter(language)
        candidate_limit = max(self.candidate_limit, limit)

        response = self.client.query_points(
            collection_name=self.collection_name,
            prefetch=[
                models.Prefetch(
                    query=query_embedding,
                    filter=language_filter,
                    limit=candidate_limit,
                ),
                models.Prefetch(
                    query=models.TextQuery(text=cleaned_query),
                    using=BM25_FIELD_NAME,
                    filter=language_filter,
                    limit=candidate_limit,
                ),
            ],
            query=models.RrfQuery(
                rrf=models.Rrf(
                    weights=[
                        self.vector_weight,
                        self.bm25_weight,
                    ],
                ),
            ),
            with_payload=True,
            limit=limit,
        )

        return [
            SearchResult(
                chunk=parse_knowledge_chunk_payload(point.payload),
                score=point.score,
            )
            for point in response.points
        ]
