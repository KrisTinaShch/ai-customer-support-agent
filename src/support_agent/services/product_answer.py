from dataclasses import dataclass
from typing import Protocol

from support_agent.llm.product_prompts import (
    PRODUCT_SYSTEM_PROMPT,
    build_product_answer_prompt,
)
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.product import ProductResponse
from support_agent.services.product_catalog import ProductCatalogService


class ProductAnswerGenerator(Protocol):
    async def generate(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
    ) -> str: ...


@dataclass(frozen=True)
class ProductAnswer:
    answer: str
    products: tuple[ProductResponse, ...]


class ProductAnswerService:
    def __init__(
        self,
        *,
        catalog_service: ProductCatalogService,
        answer_generator: ProductAnswerGenerator,
        result_limit: int = 5,
    ) -> None:
        if result_limit < 1:
            raise ValueError("Result limit must be at least 1.")

        self.catalog_service = catalog_service
        self.answer_generator = answer_generator
        self.result_limit = result_limit

    async def answer(
        self,
        *,
        question: str,
        product_query: str,
        language: DocumentLanguage,
    ) -> ProductAnswer:
        cleaned_question = question.strip()
        cleaned_product_query = product_query.strip()

        if not cleaned_question:
            raise ValueError("Question must not be empty.")

        if not cleaned_product_query:
            raise ValueError("Product query must not be empty.")

        products = await self.catalog_service.search(
            cleaned_product_query,
            language=language,
            limit=self.result_limit,
        )

        if not products:
            answer = (
                "Не намерих продукт, който съответства на търсенето."
                if language == DocumentLanguage.BULGARIAN
                else "I could not find a product matching the search."
            )

            return ProductAnswer(
                answer=answer,
                products=(),
            )

        user_prompt = build_product_answer_prompt(
            question=cleaned_question,
            products=products,
        )

        generated_answer = await self.answer_generator.generate(
            system_prompt=PRODUCT_SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        return ProductAnswer(
            answer=generated_answer.strip(),
            products=tuple(products),
        )
