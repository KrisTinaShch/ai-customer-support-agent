from collections.abc import Sequence
from typing import Protocol

from support_agent.llm.client import InvalidStructuredResponseError
from support_agent.llm.prompts import (
    FACT_EXTRACTION_SYSTEM_PROMPT,
    build_rag_user_prompt,
)
from support_agent.llm.schemas import AnswerPlan
from support_agent.rag.schemas import KnowledgeChunk


class StructuredGenerator(Protocol):
    async def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[AnswerPlan],
    ) -> AnswerPlan: ...


class FactExtractor:
    def __init__(
        self,
        generator: StructuredGenerator,
    ) -> None:
        self.generator = generator

    async def extract(
        self,
        *,
        question: str,
        chunks: Sequence[KnowledgeChunk],
    ) -> AnswerPlan:
        user_prompt = build_rag_user_prompt(
            question=question,
            chunks=chunks,
        )

        plan = await self.generator.generate_structured(
            system_prompt=FACT_EXTRACTION_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=AnswerPlan,
        )

        self._validate_source_positions(
            plan=plan,
            source_count=len(chunks),
        )

        return plan

    @staticmethod
    def _validate_source_positions(
        *,
        plan: AnswerPlan,
        source_count: int,
    ) -> None:
        invalid_positions = sorted(
            {
                fact.source_position
                for fact in plan.facts
                if fact.source_position > source_count
            }
        )

        if invalid_positions:
            raise InvalidStructuredResponseError(
                "The answer plan references sources outside "
                f"the provided context: {invalid_positions}."
            )
