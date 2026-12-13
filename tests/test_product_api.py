from decimal import Decimal
from unittest.mock import AsyncMock

from fastapi import FastAPI
from fastapi.testclient import TestClient

import support_agent.api.products as products_api
from support_agent.api.products import router
from support_agent.db.session import get_db_session
from support_agent.models.product import Product, ProductTranslation
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.product import ProductCategory


def _make_product_record() -> tuple[Product, ProductTranslation]:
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


def _create_client(session: object) -> TestClient:
    app = FastAPI()
    app.dependency_overrides[get_db_session] = lambda: session
    app.include_router(router)

    return TestClient(app)


def test_list_products_returns_requested_language_and_category(
    monkeypatch,
) -> None:
    record = _make_product_record()
    find_products = AsyncMock(return_value=[record])
    monkeypatch.setattr(products_api, "list_products", find_products)
    session = object()
    client = _create_client(session)

    response = client.get(
        "/products",
        params={
            "language": "en",
            "category": "accessories",
        },
    )

    assert response.status_code == 200
    assert response.json() == [
        {
            "slug": "carbon-travel-tripod",
            "sku": "ACC-TRI-C42",
            "brand": "Luma",
            "category": "accessories",
            "language": "en",
            "name": "Carbon Travel Tripod C42",
            "description": "A compact carbon tripod.",
            "price": "310.00",
            "currency": "EUR",
            "stock_quantity": 6,
            "image_key": "tripod",
            "badge": "Travel pick",
            "condition": "New",
            "condition_details": "New unit.",
            "included": "Tripod, ball head, and bag.",
            "compatibility": "Arca-Swiss compatible plate.",
            "warranty": "24-month store warranty.",
            "specs": [
                {
                    "label": "Load capacity",
                    "value": "12 kg",
                }
            ],
        }
    ]
    find_products.assert_awaited_once_with(
        session,
        language=DocumentLanguage.ENGLISH,
        category=ProductCategory.ACCESSORIES,
    )


def test_get_product_returns_not_found(monkeypatch) -> None:
    find_product = AsyncMock(return_value=None)
    monkeypatch.setattr(products_api, "get_product_by_slug", find_product)
    session = object()
    client = _create_client(session)

    response = client.get("/products/unknown-product")

    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found."}
    find_product.assert_awaited_once_with(
        session,
        "unknown-product",
        language=DocumentLanguage.BULGARIAN,
    )
