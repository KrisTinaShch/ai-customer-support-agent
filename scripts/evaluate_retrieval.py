from pathlib import Path

from support_agent.evaluation.loaders import (
    load_retrieval_evaluation_dataset,
)
from support_agent.evaluation.runner import (
    run_retrieval_evaluation,
)
from support_agent.rag.chunking import chunk_markdown_document
from support_agent.rag.embeddings import EmbeddingService
from support_agent.rag.loaders import load_knowledge_base
from support_agent.rag.search import InMemorySemanticSearch

KNOWLEDGE_BASE_PATH = Path("knowledge_base")
EVALUATION_DATASET_PATH = Path("evaluation/retrieval_questions.yaml")
K = 3


def main() -> None:
    documents = load_knowledge_base(KNOWLEDGE_BASE_PATH)
    chunks = [
        chunk for document in documents for chunk in chunk_markdown_document(document)
    ]
    dataset = load_retrieval_evaluation_dataset(EVALUATION_DATASET_PATH)

    embedding_service = EmbeddingService()
    search_engine = InMemorySemanticSearch(
        chunks=chunks,
        embedding_service=embedding_service,
    )

    report = run_retrieval_evaluation(
        search_engine=search_engine,
        dataset=dataset,
        k=K,
    )

    print("\nRetrieval evaluation")
    print(f"Questions: {len(report.question_results)}")
    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")
    print(f"K: {report.k}")
    print(f"Mean Recall@{report.k}: {report.mean_recall_at_k:.4f}")
    print(f"MRR@{report.k}: {report.mrr_at_k:.4f}")
    print(f"Hit Rate@{report.k}: {report.hit_rate_at_k:.4f}")

    missed_results = [
        result for result in report.question_results if result.hit_rate_at_k == 0.0
    ]

    if missed_results:
        print("\nQuestions without a relevant chunk:")

        for result in missed_results:
            print(f"- {result.question_id}")
            print(f"  Expected: {result.relevant_chunk_ids}")
            print(f"  Retrieved: {result.retrieved_chunk_ids}")
    else:
        print("\nAll questions retrieved a relevant chunk.")

    non_first_results = [
        result
        for result in report.question_results
        if 0.0 < result.reciprocal_rank_at_k < 1.0
    ]

    if non_first_results:
        print("\nRelevant chunk was not ranked first:")

        for result in non_first_results:
            relevant_ids = set(result.relevant_chunk_ids)
            relevant_rank = next(
                position
                for position, chunk_id in enumerate(
                    result.retrieved_chunk_ids,
                    start=1,
                )
                if chunk_id in relevant_ids
            )

            print(f"- {result.question_id}")
            print(f"  Relevant rank: {relevant_rank}")
            print(f"  Expected: {result.relevant_chunk_ids}")
            print(f"  Retrieved: {result.retrieved_chunk_ids}")

    for result in missed_results:
        print(f"- {result.question_id}")
        print(f"  Expected: {result.relevant_chunk_ids}")
        print(f"  Retrieved: {result.retrieved_chunk_ids}")


if __name__ == "__main__":
    main()
