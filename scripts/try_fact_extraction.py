import asyncio

from support_agent.core.config import Settings
from support_agent.llm.client import OllamaChatClient
from support_agent.llm.fact_extraction import FactExtractor
from support_agent.rag.embeddings import EmbeddingService
from support_agent.rag.qdrant import create_qdrant_client
from support_agent.rag.reranking import (
    CrossEncoderReranker,
    RerankingSearch,
)
from support_agent.rag.schemas import DocumentLanguage
from support_agent.rag.search import QdrantHybridSearch

QUESTION = "Какви данни и снимки трябва да предоставя за гаранционна заявка?"


async def run_extraction() -> None:
    settings = Settings()
    qdrant_client = create_qdrant_client()
    chat_client = OllamaChatClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
        temperature=settings.ollama_temperature,
        seed=settings.ollama_seed,
    )

    try:
        embedding_service = EmbeddingService()

        hybrid_search = QdrantHybridSearch(
            client=qdrant_client,
            embedding_service=embedding_service,
        )

        search_engine = RerankingSearch(
            search_engine=hybrid_search,
            reranker=CrossEncoderReranker(),
            candidate_limit=5,
        )

        search_results = await asyncio.to_thread(
            search_engine.search,
            query=QUESTION,
            limit=3,
            language=DocumentLanguage.BULGARIAN,
        )

        chunks = [result.chunk for result in search_results]

        print("\nRetrieved sources:")

        for position, result in enumerate(
            search_results,
            start=1,
        ):
            print(f"\n[Source {position}]")
            print(f"Chunk ID: {result.chunk.chunk_id}")
            print(f"Section: {result.chunk.section_title}")
            print(f"Score: {result.score:.4f}")
            print(result.chunk.content)

        extractor = FactExtractor(
            generator=chat_client,
        )

        plan = await extractor.extract(
            question=QUESTION,
            chunks=chunks,
        )

        print("\nExtracted answer plan:")
        print(
            "Sufficient context:",
            plan.has_sufficient_context,
        )

        for position, fact in enumerate(
            plan.facts,
            start=1,
        ):
            print(f"{position}. {fact.text} [Source {fact.source_position}]")
    finally:
        await chat_client.close()
        qdrant_client.close()


def main() -> None:
    asyncio.run(run_extraction())


if __name__ == "__main__":
    main()
