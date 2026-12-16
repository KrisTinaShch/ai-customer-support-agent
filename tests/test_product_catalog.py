import asyncio
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

import support_agent.services.product_catalog as product_catalog_module
from support_agent.models.product import Product, ProductTranslation
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.product import ProductCategory
from support_agent.services.product_catalog import ProductCatalogService


def build_session_factory() -> tuple[MagicMock, AsyncMock, MagicMock]:
    session = AsyncMock(spec=AsyncSession)
    session_context = MagicMock()
    session_context.__aenter__ = AsyncMock(return_value=session)
    session_context.__aexit__ = AsyncMock(return_value=None)
    session_factory = MagicMock(return_value=session_context)

    return session_factory, session, session_context


def make_product_record() -> tuple[Product, ProductTranslation]:
    product = Product(
        slug="carbon-travel-tripod",
        sku="ACC-TRI-C42",
        brand="Luma",
        category=ProductCategory.ACCESSORIES,
        price=Decimal("310.00"),
        currency="EUR",
        stock_quantity=6,
        image_key="tripod",
    )
    translation = ProductTranslation(
        language=DocumentLanguage.ENGLISH,
        name="Carbon Travel Tripod C42",
        description="A compact carbon tripod.",
        badge="Travel pick",
        condition="New",
        condition_details="New unit.",
        included="Tripod, ball head, and bag.",
        compatibility="Arca-Swiss compatible plate.",
        warranty="24-month store warranty.",
        specs=[
            {
                "label": "Load capacity",
                "value": "12 kg",
            }
        ],
    )

    return product, translation


def test_search_returns_product_responses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    record = make_product_record()
    find_products = AsyncMock(return_value=[record])
    session_factory, session, session_context = build_session_factory()
    service = ProductCatalogService(session_factory)

    monkeypatch.setattr(
        product_catalog_module,
        "search_products",
        find_products,
    )

    result = asyncio.run(
        service.search(
            "tripod",
            language=DocumentLanguage.ENGLISH,
            limit=3,
        )
    )

    assert len(result) == 1
    assert result[0].slug == "carbon-travel-tripod"
    assert result[0].name == "Carbon Travel Tripod C42"
    assert result[0].price == Decimal("310.00")
    find_products.assert_awaited_once_with(
        session,
        "tripod",
        language=DocumentLanguage.ENGLISH,
        limit=3,
    )
    session_context.__aexit__.assert_awaited_once()
