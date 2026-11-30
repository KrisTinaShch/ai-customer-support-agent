from collections import Counter
from typing import Self

from pydantic import BaseModel, Field, model_validator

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
