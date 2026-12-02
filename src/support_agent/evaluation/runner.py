from collections.abc import Sequence
from statistics import fmean

from support_agent.evaluation.metrics import (
    hit_rate_at_k,
    recall_at_k,
    reciprocal_rank_at_k,
)
from support_agent.evaluation.schemas import (
    RetrievalEvaluationDataset,
    RetrievalEvaluationQuestionResult,
    RetrievalEvaluationReport,
)
from support_agent.evaluation.validation import (
    validate_retrieval_evaluation_references,
)
from support_agent.rag.schemas import KnowledgeChunk
from support_agent.rag.search import SemanticSearch


def run_retrieval_evaluation(
    search_engine: SemanticSearch,
    dataset: RetrievalEvaluationDataset,
    chunks: Sequence[KnowledgeChunk],
    k: int,
) -> RetrievalEvaluationReport:

    if k < 1:
        raise ValueError("K must be greater than zero.")

    validate_retrieval_evaluation_references(
        dataset=dataset,
        chunks=chunks,
    )

    question_results: list[RetrievalEvaluationQuestionResult] = []

    for question in dataset.questions:
        search_results = search_engine.search(
            query=question.query,
            limit=k,
            language=question.language,
        )
        retrieved_chunk_ids = [result.chunk.chunk_id for result in search_results]

        question_result = RetrievalEvaluationQuestionResult(
            question_id=question.question_id,
            language=question.language,
            retrieved_chunk_ids=retrieved_chunk_ids,
            relevant_chunk_ids=question.relevant_chunk_ids,
            recall_at_k=recall_at_k(
                retrieved_chunk_ids=retrieved_chunk_ids,
                relevant_chunk_ids=question.relevant_chunk_ids,
                k=k,
            ),
            reciprocal_rank_at_k=reciprocal_rank_at_k(
                retrieved_chunk_ids=retrieved_chunk_ids,
                relevant_chunk_ids=question.relevant_chunk_ids,
                k=k,
            ),
            hit_rate_at_k=hit_rate_at_k(
                retrieved_chunk_ids=retrieved_chunk_ids,
                relevant_chunk_ids=question.relevant_chunk_ids,
                k=k,
            ),
        )
        question_results.append(question_result)

    return RetrievalEvaluationReport(
        k=k,
        mean_recall_at_k=fmean(result.recall_at_k for result in question_results),
        mrr_at_k=fmean(result.reciprocal_rank_at_k for result in question_results),
        hit_rate_at_k=fmean(result.hit_rate_at_k for result in question_results),
        question_results=question_results,
    )
