import asyncio
from dataclasses import dataclass
from typing import Protocol

from support_agent.llm.citations import (
    CitedSource,
    InvalidCitationError,
    MissingCitationError,
    resolve_citations,
)
from support_agent.llm.fact_extraction import FactExtractor
from support_agent.llm.prompts import (
    SYSTEM_PROMPT,
    EmptyContextError,
    build_answer_from_plan_prompt,
    build_citation_retry_prompt,
)
from support_agent.rag.schemas import DocumentLanguage
from support_agent.rag.search import SemanticSearch


class AnswerGenerator(Protocol):
    async def generate(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
    ) -> str: ...


@dataclass(frozen=True)
class RagAnswer:
    answer: str
    sources: tuple[CitedSource, ...]


class RagAnswerService:
    def __init__(
        self,
        *,
        search_engine: SemanticSearch,
        fact_extractor: FactExtractor,
        answer_generator: AnswerGenerator,
        result_limit: int = 3,
    ) -> None:
        if result_limit < 1:
            raise ValueError("Result limit must be at least 1.")

        self.search_engine = search_engine
        self.fact_extractor = fact_extractor
        self.answer_generator = answer_generator
        self.result_limit = result_limit

    async def answer(
        self,
        *,
        question: str,
        language: DocumentLanguage | None = None,
    ) -> RagAnswer:
        cleaned_question = question.strip()

        if not cleaned_question:
            raise ValueError("Question must not be empty.")

        search_results = await asyncio.to_thread(
            self.search_engine.search,
            query=cleaned_question,
            limit=self.result_limit,
            language=language,
        )

        chunks = tuple(result.chunk for result in search_results)

        if not chunks:
            raise EmptyContextError("At least one knowledge chunk is required.")

        plan = await self.fact_extractor.extract(
            question=cleaned_question,
            chunks=chunks[:1],
        )

        if not plan.has_sufficient_context and len(chunks) > 1:
            plan = await self.fact_extractor.extract(
                question=cleaned_question,
                chunks=chunks,
            )

        user_prompt = build_answer_from_plan_prompt(
            question=cleaned_question,
            plan=plan,
        )

        generated_answer = await self.answer_generator.generate(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        allowed_source_positions = tuple(
            dict.fromkeys(fact.source_position for fact in plan.facts)
        )

        try:
            cited_sources = resolve_citations(
                answer=generated_answer,
                chunks=chunks,
                allowed_positions=allowed_source_positions,
            )
        except (InvalidCitationError, MissingCitationError):
            retry_prompt = build_citation_retry_prompt(
                user_prompt=user_prompt,
                allowed_source_positions=allowed_source_positions,
            )
            generated_answer = await self.answer_generator.generate(
                system_prompt=SYSTEM_PROMPT,
                user_prompt=retry_prompt,
            )
            cited_sources = resolve_citations(
                answer=generated_answer,
                chunks=chunks,
                allowed_positions=allowed_source_positions,
            )

        return RagAnswer(
            answer=generated_answer,
            sources=cited_sources,
        )
