from collections.abc import Sequence
from typing import Protocol

from sentence_transformers import CrossEncoder

from support_agent.rag.schemas import DocumentLanguage
from support_agent.rag.search import SearchResult, SemanticSearch

DEFAULT_RERANKER_MODEL_NAME = "BAAI/bge-reranker-v2-m3"


class Reranker(Protocol):
    def rerank(
        self,
        query: str,
        results: Sequence[SearchResult],
        limit: int = 3,
    ) -> list[SearchResult]: ...


class RerankingSearch:
    def __init__(
        self,
        search_engine: SemanticSearch,
        reranker: Reranker,
        candidate_limit: int = 10,
    ) -> None:
        if candidate_limit < 1:
            raise ValueError("Candidate limit must be at least 1.")

        self.search_engine = search_engine
        self.reranker = reranker
        self.candidate_limit = candidate_limit

    def search(
        self,
        query: str,
        limit: int = 3,
        language: DocumentLanguage | None = None,
    ) -> list[SearchResult]:
        candidate_limit = max(self.candidate_limit, limit)

        candidates = self.search_engine.search(
            query=query,
            limit=candidate_limit,
            language=language,
        )

        return self.reranker.rerank(
            query=query,
            results=candidates,
            limit=limit,
        )


class CrossEncoderReranker:
    def __init__(
        self,
        model_name: str = DEFAULT_RERANKER_MODEL_NAME,
        model: CrossEncoder | None = None,
    ) -> None:
        self.model = model or CrossEncoder(model_name)

    def rerank(
        self,
        query: str,
        results: Sequence[SearchResult],
        limit: int = 3,
    ) -> list[SearchResult]:
        cleaned_query = query.strip()

        if not cleaned_query:
            raise ValueError("Query must not be empty.")

        if limit < 1:
            raise ValueError("Reranking limit must be at least 1.")

        if not results:
            return []

        query_passage_pairs = [
            (
                cleaned_query,
                self._prepare_passage(result),
            )
            for result in results
        ]

        scores = self.model.predict(
            query_passage_pairs,
            show_progress_bar=False,
        )

        reranked_results = [
            SearchResult(
                chunk=result.chunk,
                score=float(score),
            )
            for result, score in zip(
                results,
                scores,
                strict=True,
            )
        ]

        reranked_results.sort(
            key=lambda result: result.score,
            reverse=True,
        )

        return reranked_results[:limit]

    @staticmethod
    def _prepare_passage(result: SearchResult) -> str:
        parts = [result.chunk.document_title]

        if result.chunk.section_title:
            parts.append(result.chunk.section_title)

        parts.append(result.chunk.content)

        return "\n\n".join(parts)
