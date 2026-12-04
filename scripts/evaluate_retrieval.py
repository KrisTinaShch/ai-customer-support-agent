import argparse
from pathlib import Path
from time import perf_counter

from support_agent.evaluation.loaders import (
    load_retrieval_evaluation_dataset,
)
from support_agent.evaluation.runner import (
    run_retrieval_evaluation,
)
from support_agent.rag.chunking import chunk_markdown_document
from support_agent.rag.embeddings import (
    DEFAULT_MODEL_NAME,
    EmbeddingService,
)
from support_agent.rag.loaders import load_knowledge_base
from support_agent.rag.qdrant import create_qdrant_client
from support_agent.rag.reranking import (
    DEFAULT_RERANKER_MODEL_NAME,
    CrossEncoderReranker,
    RerankingSearch,
)
from support_agent.rag.search import (
    InMemorySemanticSearch,
    QdrantBM25Search,
    QdrantHybridSearch,
    QdrantSemanticSearch,
)

KNOWLEDGE_BASE_PATH = Path("knowledge_base")
EVALUATION_DATASET_PATH = Path("evaluation/retrieval_questions.yaml")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate semantic retrieval quality.")
    parser.add_argument(
        "--backend",
        choices=("memory", "qdrant", "bm25", "hybrid"),
        default="memory",
        help="Retrieval backend to evaluate.",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL_NAME,
        help="Sentence Transformers model name.",
    )
    parser.add_argument(
        "--k",
        type=int,
        default=3,
        help="Number of search results to evaluate.",
    )
    parser.add_argument(
        "--vector-weight",
        type=float,
        default=1.0,
        help="Vector search weight used by hybrid RRF.",
    )
    parser.add_argument(
        "--bm25-weight",
        type=float,
        default=1.0,
        help="BM25 search weight used by hybrid RRF.",
    )
    parser.add_argument(
        "--rerank",
        action="store_true",
        help="Rerank retrieved candidates with a cross-encoder.",
    )
    parser.add_argument(
        "--reranker-model",
        default=DEFAULT_RERANKER_MODEL_NAME,
        help="Cross-encoder model used for reranking.",
    )
    parser.add_argument(
        "--candidate-limit",
        type=int,
        default=10,
        help="Number of candidates passed to the reranker.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_arguments()
    documents = load_knowledge_base(KNOWLEDGE_BASE_PATH)
    chunks = [
        chunk for document in documents for chunk in chunk_markdown_document(document)
    ]
    dataset = load_retrieval_evaluation_dataset(EVALUATION_DATASET_PATH)

    client = None

    if args.backend == "memory":
        embedding_service = EmbeddingService(
            model_name=args.model,
        )

        indexing_started_at = perf_counter()

        search_engine = InMemorySemanticSearch(
            chunks=chunks,
            embedding_service=embedding_service,
        )

        indexing_seconds = perf_counter() - indexing_started_at
    else:
        if args.backend != "bm25" and args.model != DEFAULT_MODEL_NAME:
            raise ValueError(
                f"The Qdrant collection is indexed with {DEFAULT_MODEL_NAME}."
            )

        client = create_qdrant_client()

        if args.backend == "bm25":
            search_engine = QdrantBM25Search(
                client=client,
            )
        else:
            embedding_service = EmbeddingService(
                model_name=args.model,
            )

            if args.backend == "qdrant":
                search_engine = QdrantSemanticSearch(
                    client=client,
                    embedding_service=embedding_service,
                )
            else:
                search_engine = QdrantHybridSearch(
                    client=client,
                    embedding_service=embedding_service,
                    vector_weight=args.vector_weight,
                    bm25_weight=args.bm25_weight,
                )
        indexing_seconds = None

    if args.rerank:
        reranker = CrossEncoderReranker(
            model_name=args.reranker_model,
        )
        search_engine = RerankingSearch(
            search_engine=search_engine,
            reranker=reranker,
            candidate_limit=args.candidate_limit,
        )

    evaluation_started_at = perf_counter()

    try:
        report = run_retrieval_evaluation(
            search_engine=search_engine,
            dataset=dataset,
            chunks=chunks,
            k=args.k,
        )
    finally:
        if client is not None:
            client.close()

    evaluation_seconds = perf_counter() - evaluation_started_at
    average_query_latency_ms = evaluation_seconds / len(report.question_results) * 1000
    print("\nRetrieval evaluation")
    print(f"Backend: {args.backend}")
    if args.backend == "hybrid":
        print(f"Vector weight: {args.vector_weight}")
        print(f"BM25 weight: {args.bm25_weight}")
    if args.backend != "bm25":
        print(f"Model: {args.model}")
    if args.rerank:
        print(f"Reranker model: {args.reranker_model}")
        print(f"Candidate limit: {args.candidate_limit}")
    print(f"Questions: {len(report.question_results)}")
    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")
    if indexing_seconds is not None:
        print(f"Indexing time: {indexing_seconds:.3f} s")
    print(f"Evaluation time: {evaluation_seconds:.3f} s")
    print(f"Average query latency: {average_query_latency_ms:.2f} ms")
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


if __name__ == "__main__":
    main()
