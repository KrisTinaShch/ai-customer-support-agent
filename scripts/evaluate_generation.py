import asyncio
from pathlib import Path

from support_agent.core.config import Settings
from support_agent.evaluation.judge import GenerationJudge
from support_agent.evaluation.loaders import (
    load_generation_evaluation_dataset,
)
from support_agent.evaluation.runner import (
    run_generation_evaluation,
)
from support_agent.llm.client import OllamaChatClient
from support_agent.llm.fact_extraction import FactExtractor
from support_agent.rag.embeddings import EmbeddingService
from support_agent.rag.qdrant import create_qdrant_client
from support_agent.rag.reranking import (
    CrossEncoderReranker,
    RerankingSearch,
)
from support_agent.rag.search import QdrantHybridSearch
from support_agent.services.rag_answer import RagAnswerService

EVALUATION_DATASET_PATH = Path("evaluation/generation_questions.yaml")


async def run_evaluation() -> None:
    settings = Settings()
    dataset = load_generation_evaluation_dataset(EVALUATION_DATASET_PATH)

    qdrant_client = create_qdrant_client()
    chat_client = OllamaChatClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
        temperature=settings.ollama_temperature,
        seed=settings.ollama_seed,
    )
    fact_extractor = FactExtractor(
        generator=chat_client,
    )
    judge = GenerationJudge(
        answer_generator=chat_client,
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
            fact_extractor=fact_extractor,
            answer_generator=chat_client,
            result_limit=3,
        )

        report = await run_generation_evaluation(
            answer_service=answer_service,
            embedding_service=embedding_service,
            dataset=dataset,
            judge=judge,
        )
    finally:
        await chat_client.close()
        qdrant_client.close()

    print("\nGeneration evaluation")
    print(f"Model: {settings.ollama_model}")
    print(f"Questions: {len(report.question_results)}")
    print(f"Mean citation precision: {report.mean_citation_precision:.4f}")
    print(f"Mean citation recall: {report.mean_citation_recall:.4f}")
    print(f"Mean semantic similarity: {report.mean_semantic_similarity:.4f}")
    print(f"Mean response latency: {report.mean_latency_seconds:.3f} s")
    print(f"Mean faithfulness: {report.mean_faithfulness_score:.4f}")
    print(f"Mean completeness: {report.mean_completeness_score:.4f}")
    print(f"Mean answer relevance: {report.mean_answer_relevance_score:.4f}")
    print(f"Mean language correctness: {report.mean_language_correctness_score:.4f}")

    print("\nQuestion results:")

    for result in report.question_results:
        print(f"\n- {result.question_id}")
        print(f"  Citation precision: {result.citation_precision:.4f}")
        print(f"  Citation recall: {result.citation_recall:.4f}")
        print(f"  Semantic similarity: {result.semantic_similarity:.4f}")
        print(f"  Latency: {result.latency_seconds:.3f} s")
        print(f"  Cited chunks: {result.cited_chunk_ids}")
        print(f"  Answer: {result.generated_answer}")
        print(f"  Faithfulness: {result.faithfulness_score:.4f}")
        print(f"  Reason: {result.faithfulness_reason}")
        print(f"  Completeness: {result.completeness_score:.4f}")
        print(f"  Reason: {result.completeness_reason}")
        print(f"  Answer relevance: {result.answer_relevance_score:.4f}")
        print(f"  Reason: {result.answer_relevance_reason}")
        print(f"  Language correctness: {result.language_correctness_score:.4f}")
        print(f"  Reason: {result.language_correctness_reason}")


def main() -> None:
    asyncio.run(run_evaluation())


if __name__ == "__main__":
    main()
