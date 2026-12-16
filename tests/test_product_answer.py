import asyncio
from decimal import Decimal
from unittest.mock import AsyncMock, Mock

from support_agent.llm.product_prompts import PRODUCT_SYSTEM_PROMPT
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.product import ProductCategory, ProductResponse
from support_agent.services.product_answer import ProductAnswerService
from support_agent.services.product_catalog import ProductCatalogService


def make_product() -> ProductResponse:
    return ProductResponse(
        slug="carbon-travel-tripod",
        sku="ACC-TRI-C42",
        brand="Luma",
        category=ProductCategory.ACCESSORIES,
        language=DocumentLanguage.BULGARIAN,
        name="Карбонов статив C42",
        description="Компактен карбонов статив.",
        price=Decimal("310.00"),
        currency="EUR",
        stock_quantity=6,
        image_key="tripod",
        badge="За пътуване",
        condition="Нов",
        condition_details="Нов продукт.",
        included="Статив, глава и чанта.",
        compatibility="Съвместима Arca-Swiss плочка.",
        warranty="24 месеца гаранция.",
        specs=[
            {
                "label": "Товароносимост",
                "value": "12 kg",
            }
        ],
    )


def test_answer_uses_catalog_products_as_llm_context() -> None:
    product = make_product()
    catalog_service = Mock(spec=ProductCatalogService)
    catalog_service.search = AsyncMock(return_value=[product])
    answer_generator = Mock()
    answer_generator.generate = AsyncMock(
        return_value="  Стативът струва 310 EUR и е в наличност.  "
    )
    service = ProductAnswerService(
        catalog_service=catalog_service,
        answer_generator=answer_generator,
        result_limit=3,
    )

    result = asyncio.run(
        service.answer(
            question="Колко струва стативът и има ли го?",
            product_query="Карбонов статив C42",
            language=DocumentLanguage.BULGARIAN,
        )
    )

    assert result.answer == "Стативът струва 310 EUR и е в наличност."
    assert result.products == (product,)
    catalog_service.search.assert_awaited_once_with(
        "Карбонов статив C42",
        language=DocumentLanguage.BULGARIAN,
        limit=3,
    )

    generation_call = answer_generator.generate.await_args.kwargs
    assert generation_call["system_prompt"] == PRODUCT_SYSTEM_PROMPT
    assert "Name: Карбонов статив C42" in generation_call["user_prompt"]
    assert "Price: 310.00 EUR" in generation_call["user_prompt"]
    assert "Stock quantity: 6" in generation_call["user_prompt"]
    assert "Колко струва стативът и има ли го?" in generation_call["user_prompt"]


def test_answer_does_not_call_llm_when_product_is_not_found() -> None:
    catalog_service = Mock(spec=ProductCatalogService)
    catalog_service.search = AsyncMock(return_value=[])
    answer_generator = Mock()
    answer_generator.generate = AsyncMock()
    service = ProductAnswerService(
        catalog_service=catalog_service,
        answer_generator=answer_generator,
    )

    result = asyncio.run(
        service.answer(
            question="Имате ли несъществуващ продукт?",
            product_query="несъществуващ продукт",
            language=DocumentLanguage.BULGARIAN,
        )
    )

    assert result.answer == "Не намерих продукт, който съответства на търсенето."
    assert result.products == ()
    answer_generator.generate.assert_not_awaited()
