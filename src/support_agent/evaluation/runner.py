import asyncio
from collections.abc import Sequence
from statistics import fmean
from time import perf_counter

from support_agent.evaluation.generation_metrics import (
    citation_precision,
    citation_recall,
    cosine_similarity,
)
from support_agent.evaluation.judge import GenerationJudge
from support_agent.evaluation.metrics import (
    hit_rate_at_k,
    recall_at_k,
    reciprocal_rank_at_k,
)
from support_agent.evaluation.schemas import (
    GenerationEvaluationDataset,
    GenerationEvaluationQuestionResult,
    GenerationEvaluationReport,
    RetrievalEvaluationDataset,
    RetrievalEvaluationQuestionResult,
    RetrievalEvaluationReport,
)
from support_agent.evaluation.validation import (
    validate_retrieval_evaluation_references,
)
from support_agent.rag.embeddings import EmbeddingService
from support_agent.rag.schemas import KnowledgeChunk
from support_agent.rag.search import SemanticSearch
from support_agent.services.rag_answer import RagAnswerService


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


async def run_generation_evaluation(
    answer_service: RagAnswerService,
    embedding_service: EmbeddingService,
    judge: GenerationJudge,
    dataset: GenerationEvaluationDataset,
) -> GenerationEvaluationReport:
    question_results: list[GenerationEvaluationQuestionResult] = []

    for question in dataset.questions:
        started_at = perf_counter()

        rag_answer = await answer_service.answer(
            question=question.query,
            language=question.language,
        )

        latency_seconds = perf_counter() - started_at

        generated_embedding = await asyncio.to_thread(
            embedding_service.embed_query,
            rag_answer.answer,
        )
        reference_embedding = await asyncio.to_thread(
            embedding_service.embed_query,
            question.reference_answer,
        )

        cited_chunk_ids = [source.chunk.chunk_id for source in rag_answer.sources]

        judge_result = await judge.evaluate(
            question=question.query,
            expected_language=question.language,
            reference_answer=question.reference_answer,
            generated_answer=rag_answer.answer,
            sources=rag_answer.sources,
        )

        question_result = GenerationEvaluationQuestionResult(
            question_id=question.question_id,
            language=question.language,
            generated_answer=rag_answer.answer,
            reference_answer=question.reference_answer,
            cited_chunk_ids=cited_chunk_ids,
            relevant_chunk_ids=question.relevant_chunk_ids,
            citation_precision=citation_precision(
                cited_chunk_ids=cited_chunk_ids,
                relevant_chunk_ids=question.relevant_chunk_ids,
            ),
            citation_recall=citation_recall(
                cited_chunk_ids=cited_chunk_ids,
                relevant_chunk_ids=question.relevant_chunk_ids,
            ),
            semantic_similarity=cosine_similarity(
                first_vector=generated_embedding,
                second_vector=reference_embedding,
            ),
            latency_seconds=latency_seconds,
            faithfulness_score=(judge_result.faithfulness.score),
            faithfulness_reason=(judge_result.faithfulness.reason),
            completeness_score=(judge_result.completeness.score),
            completeness_reason=(judge_result.completeness.reason),
            answer_relevance_score=(judge_result.answer_relevance.score),
            answer_relevance_reason=(judge_result.answer_relevance.reason),
            language_correctness_score=(judge_result.language_correctness.score),
            language_correctness_reason=(judge_result.language_correctness.reason),
        )

        question_results.append(question_result)

    return GenerationEvaluationReport(
        mean_citation_precision=fmean(
            result.citation_precision for result in question_results
        ),
        mean_citation_recall=fmean(
            result.citation_recall for result in question_results
        ),
        mean_semantic_similarity=fmean(
            result.semantic_similarity for result in question_results
        ),
        mean_latency_seconds=fmean(
            result.latency_seconds for result in question_results
        ),
        mean_faithfulness_score=fmean(
            result.faithfulness_score for result in question_results
        ),
        mean_completeness_score=fmean(
            result.completeness_score for result in question_results
        ),
        mean_answer_relevance_score=fmean(
            result.answer_relevance_score for result in question_results
        ),
        mean_language_correctness_score=fmean(
            result.language_correctness_score for result in question_results
        ),
        question_results=question_results,
    )
