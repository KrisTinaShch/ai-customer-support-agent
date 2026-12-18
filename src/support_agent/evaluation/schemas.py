from collections import Counter
from typing import Self

from pydantic import BaseModel, Field, model_validator

from support_agent.agent.schemas import AgentAction
from support_agent.rag.schemas import DocumentLanguage


class RetrievalEvaluationQuestion(BaseModel):
    question_id: str = Field(min_length=1)
    language: DocumentLanguage
    query: str = Field(min_length=1)
    relevant_chunk_ids: list[str] = Field(min_length=1)


class RetrievalEvaluationDataset(BaseModel):
    version: str = Field(min_length=1)
    questions: list[RetrievalEvaluationQuestion] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_unique_question_ids(self) -> Self:
        question_id_counts = Counter(
            question.question_id for question in self.questions
        )

        duplicate_ids = sorted(
            question_id
            for question_id, count in question_id_counts.items()
            if count > 1
        )

        if duplicate_ids:
            formatted_ids = ", ".join(duplicate_ids)

            raise ValueError(
                f"Question IDs must be unique. Duplicates: {formatted_ids}"
            )

        return self


class GenerationEvaluationQuestion(RetrievalEvaluationQuestion):
    reference_answer: str = Field(min_length=1)


class GenerationEvaluationDataset(BaseModel):
    version: str = Field(min_length=1)
    questions: list[GenerationEvaluationQuestion] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_unique_question_ids(self) -> Self:
        question_id_counts = Counter(
            question.question_id for question in self.questions
        )

        duplicate_ids = sorted(
            question_id
            for question_id, count in question_id_counts.items()
            if count > 1
        )

        if duplicate_ids:
            formatted_ids = ", ".join(duplicate_ids)

            raise ValueError(
                f"Question IDs must be unique. Duplicates: {formatted_ids}"
            )

        return self


class AgentEvaluationCase(BaseModel):
    case_id: str = Field(min_length=1)
    language: DocumentLanguage
    message: str = Field(min_length=1)
    expected_action: AgentAction
    expected_order_number: str | None = Field(
        default=None,
        min_length=1,
    )
    expected_product_slug: str | None = Field(
        default=None,
        min_length=1,
    )


class AgentEvaluationDataset(BaseModel):
    version: str = Field(min_length=1)
    cases: list[AgentEvaluationCase] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_unique_case_ids(self) -> Self:
        case_id_counts = Counter(
            evaluation_case.case_id for evaluation_case in self.cases
        )

        duplicate_ids = sorted(
            case_id for case_id, count in case_id_counts.items() if count > 1
        )

        if duplicate_ids:
            formatted_ids = ", ".join(duplicate_ids)

            raise ValueError(f"Case IDs must be unique. Duplicates: {formatted_ids}")

        return self


class AgentEvaluationCaseResult(BaseModel):
    case_id: str = Field(min_length=1)
    language: DocumentLanguage

    expected_action: AgentAction
    actual_action: AgentAction
    action_correct: bool

    expected_order_number: str | None = None
    actual_order_number: str | None = None
    order_number_correct: bool | None = None

    expected_product_slug: str | None = None
    actual_product_query: str | None = None
    retrieved_product_slugs: list[str] = Field(default_factory=list)
    product_hit: bool | None = None

    routing_reason: str = Field(min_length=1)
    latency_seconds: float = Field(ge=0.0)


class AgentEvaluationReport(BaseModel):
    action_accuracy: float = Field(
        ge=0.0,
        le=1.0,
    )

    order_number_case_count: int = Field(ge=0)
    order_number_accuracy: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
    )

    product_case_count: int = Field(ge=0)
    product_hit_rate: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
    )

    mean_routing_latency_seconds: float = Field(ge=0.0)

    case_results: list[AgentEvaluationCaseResult] = Field(
        min_length=1,
    )


class RetrievalEvaluationQuestionResult(BaseModel):
    question_id: str = Field(min_length=1)
    language: DocumentLanguage
    retrieved_chunk_ids: list[str]
    relevant_chunk_ids: list[str] = Field(min_length=1)
    recall_at_k: float = Field(ge=0.0, le=1.0)
    reciprocal_rank_at_k: float = Field(ge=0.0, le=1.0)
    hit_rate_at_k: float = Field(ge=0.0, le=1.0)


class RetrievalEvaluationReport(BaseModel):
    k: int = Field(gt=0)
    mean_recall_at_k: float = Field(ge=0.0, le=1.0)
    mrr_at_k: float = Field(ge=0.0, le=1.0)
    hit_rate_at_k: float = Field(ge=0.0, le=1.0)
    question_results: list[RetrievalEvaluationQuestionResult] = Field(min_length=1)


class GenerationEvaluationQuestionResult(BaseModel):
    question_id: str = Field(min_length=1)
    language: DocumentLanguage
    generated_answer: str = Field(min_length=1)
    reference_answer: str = Field(min_length=1)
    cited_chunk_ids: list[str]
    relevant_chunk_ids: list[str] = Field(min_length=1)
    citation_precision: float = Field(ge=0.0, le=1.0)
    citation_recall: float = Field(ge=0.0, le=1.0)
    semantic_similarity: float = Field(ge=-1.0, le=1.0)
    latency_seconds: float = Field(ge=0.0)
    faithfulness_score: float = Field(ge=0.0, le=1.0)
    faithfulness_reason: str = Field(min_length=1)
    completeness_score: float = Field(ge=0.0, le=1.0)
    completeness_reason: str = Field(min_length=1)
    answer_relevance_score: float = Field(ge=0.0, le=1.0)
    answer_relevance_reason: str = Field(min_length=1)
    language_correctness_score: float = Field(
        ge=0.0,
        le=1.0,
    )
    language_correctness_reason: str = Field(min_length=1)


class GenerationEvaluationReport(BaseModel):
    mean_citation_precision: float = Field(ge=0.0, le=1.0)
    mean_citation_recall: float = Field(ge=0.0, le=1.0)
    mean_semantic_similarity: float = Field(ge=-1.0, le=1.0)
    mean_latency_seconds: float = Field(ge=0.0)
    mean_faithfulness_score: float = Field(
        ge=0.0,
        le=1.0,
    )
    mean_completeness_score: float = Field(
        ge=0.0,
        le=1.0,
    )
    mean_answer_relevance_score: float = Field(
        ge=0.0,
        le=1.0,
    )
    mean_language_correctness_score: float = Field(
        ge=0.0,
        le=1.0,
    )
    question_results: list[GenerationEvaluationQuestionResult] = Field(min_length=1)


class JudgeMetricResult(BaseModel):
    score: float = Field(ge=0.0, le=1.0)
    reason: str = Field(min_length=1)


class GenerationJudgeResult(BaseModel):
    faithfulness: JudgeMetricResult
    completeness: JudgeMetricResult
    answer_relevance: JudgeMetricResult
    language_correctness: JudgeMetricResult
