import asyncio
from pathlib import Path

from support_agent.core.config import Settings
from support_agent.evaluation.loaders import (
    load_generation_evaluation_dataset,
)
from support_agent.evaluation.runner import (
    run_generation_evaluation,
)
from support_agent.llm.client import OllamaChatClient
from support_agent.rag.embeddings import EmbeddingService
from support_agent.rag.qdrant import create_qdrant_client
from support_agent.rag.reranking import (
    CrossEncoderReranker,
    RerankingSearch,
)
from support_agent.rag.search import QdrantHybridSearch
from support_agent.services.rag_answer import RagAnswerService

EVALUATION_DATASET_PATH = Path(
    "evaluation/generation_questions.yaml"
)


async def run_evaluation() -> None:
    settings = Settings()
    dataset = load_generation_evaluation_dataset(
        EVALUATION_DATASET_PATH
    )

    qdrant_client = create_qdrant_client()
    chat_client = OllamaChatClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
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

        answer_service = RagAnswerService(
            search_engine=search_engine,
            answer_generator=chat_client,
            result_limit=3,
        )

        report = await run_generation_evaluation(
            answer_service=answer_service,
            embedding_service=embedding_service,
            dataset=dataset,
        )
    finally:
        await chat_client.close()
        qdrant_client.close()

    print("\nGeneration evaluation")
    print(f"Model: {settings.ollama_model}")
    print(f"Questions: {len(report.question_results)}")
    print(
        "Mean citation precision: "
        f"{report.mean_citation_precision:.4f}"
    )
    print(
        "Mean citation recall: "
        f"{report.mean_citation_recall:.4f}"
    )
    print(
        "Mean semantic similarity: "
        f"{report.mean_semantic_similarity:.4f}"
    )
    print(
        "Mean response latency: "
        f"{report.mean_latency_seconds:.3f} s"
    )

    print("\nQuestion results:")

    for result in report.question_results:
        print(f"\n- {result.question_id}")
        print(
            "  Citation precision: "
            f"{result.citation_precision:.4f}"
        )
        print(
            "  Citation recall: "
            f"{result.citation_recall:.4f}"
        )
        print(
            "  Semantic similarity: "
            f"{result.semantic_similarity:.4f}"
        )
        print(f"  Latency: {result.latency_seconds:.3f} s")
        print(f"  Cited chunks: {result.cited_chunk_ids}")
        print(f"  Answer: {result.generated_answer}")


def main() -> None:
    asyncio.run(run_evaluation())


if __name__ == "__main__":
    main()