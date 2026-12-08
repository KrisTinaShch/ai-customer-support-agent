import asyncio

from support_agent.core.config import Settings
from support_agent.llm.client import OllamaChatClient
from support_agent.llm.prompts import (
    SYSTEM_PROMPT,
    build_rag_user_prompt,
)
from support_agent.rag.embeddings import EmbeddingService
from support_agent.rag.qdrant import create_qdrant_client
from support_agent.rag.reranking import (
    CrossEncoderReranker,
    RerankingSearch,
)
from support_agent.rag.schemas import DocumentLanguage
from support_agent.rag.search import QdrantHybridSearch


async def main() -> None:
    language = DocumentLanguage(input("Enter language (en/bg): ").strip().lower())
    question = input("Enter a question: ").strip()

    embedding_service = EmbeddingService()
    qdrant_client = create_qdrant_client()

    try:
        hybrid_search = QdrantHybridSearch(
            client=qdrant_client,
            embedding_service=embedding_service,
        )
        search_engine = RerankingSearch(
            search_engine=hybrid_search,
            reranker=CrossEncoderReranker(),
            candidate_limit=5,
        )

        results = search_engine.search(
            query=question,
            limit=3,
            language=language,
        )
    finally:
        qdrant_client.close()

    chunks = [result.chunk for result in results]

    user_prompt = build_rag_user_prompt(
        question=question,
        chunks=chunks,
    )

    print("\nSystem prompt:\n")
    print(SYSTEM_PROMPT)

    print("\nUser prompt:\n")
    print(user_prompt)

    settings = Settings()

    chat_client = OllamaChatClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
        temperature=settings.ollama_temperature,
        seed=settings.ollama_seed,
    )

    try:
        answer = await chat_client.generate(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )
    finally:
        await chat_client.close()

    print("\nGenerated answer:\n")
    print(answer)


if __name__ == "__main__":
    asyncio.run(main())
