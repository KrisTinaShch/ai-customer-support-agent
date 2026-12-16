from datetime import date
from decimal import Decimal
from pathlib import Path
from unittest.mock import AsyncMock, Mock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from support_agent.agent.schemas import AgentAction
from support_agent.api.agent import router
from support_agent.llm.citations import CitedSource
from support_agent.rag.schemas import (
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
)
from support_agent.schemas.order import OrderResponse, OrderStatus
from support_agent.schemas.product import ProductCategory, ProductResponse
from support_agent.services.agent import (
    AgentResult,
    AgentService,
    NoPendingCancellationError,
)

CONVERSATION_ID = "123e4567-e89b-12d3-a456-426614174000"


def _create_client(service: AgentService) -> TestClient:
    app = FastAPI()
    app.state.agent_service = service
    app.include_router(router)
    return TestClient(app)


def _make_chunk() -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id="returns-policy-en:0",
        document_id="returns-policy-en",
        source_id="returns-policy",
        language=DocumentLanguage.ENGLISH,
        category=DocumentCategory.POLICY,
        document_title="Returns and refunds",
        section_title="Return eligibility",
        chunk_index=0,
        version="1.0",
        updated_at=date(2026, 12, 1),
        content="Unused products can be returned within 14 calendar days.",
        source_path=Path("returns.en.md"),
    )


def _make_product() -> ProductResponse:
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
        specs=[],
    )


def test_agent_message_returns_answer_and_sources() -> None:
    chunk = _make_chunk()
    service = Mock(spec=AgentService)
    service.send_message = AsyncMock(
        return_value=AgentResult(
            conversation_id=CONVERSATION_ID,
            action=AgentAction.SEARCH_KNOWLEDGE,
            answer="Unused products can be returned within 14 days. [Source 1]",
            sources=(CitedSource(position=1, chunk=chunk),),
            order=None,
            requires_confirmation=False,
        )
    )
    client = _create_client(service)

    response = client.post(
        "/agent/messages",
        json={
            "message": "  How long do I have to return a product?  ",
            "language": "en",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "conversation_id": CONVERSATION_ID,
        "action": "search_knowledge",
        "answer": "Unused products can be returned within 14 days. [Source 1]",
        "sources": [
            {
                "position": 1,
                "chunk_id": "returns-policy-en:0",
                "document_title": "Returns and refunds",
                "section_title": "Return eligibility",
                "content": "Unused products can be returned within 14 calendar days.",
            }
        ],
        "order": None,
        "products": [],
        "requires_confirmation": False,
    }
    service.send_message.assert_awaited_once_with(
        message="How long do I have to return a product?",
        language=DocumentLanguage.ENGLISH,
    )


def test_agent_message_returns_matching_products() -> None:
    product = _make_product()
    service = Mock(spec=AgentService)
    service.send_message = AsyncMock(
        return_value=AgentResult(
            conversation_id=CONVERSATION_ID,
            action=AgentAction.SEARCH_PRODUCTS,
            answer="Стативът струва 310 EUR и е в наличност.",
            sources=(),
            order=None,
            products=(product,),
            requires_confirmation=False,
        )
    )
    client = _create_client(service)

    response = client.post(
        "/agent/messages",
        json={
            "message": "Колко струва Карбонов статив C42?",
            "language": "bg",
        },
    )

    assert response.status_code == 200
    assert response.json()["products"] == [
        product.model_dump(mode="json"),
    ]


def test_agent_confirmation_returns_canceled_order() -> None:
    canceled_order = OrderResponse(
        order_number="DEMO-1002",
        status=OrderStatus.CANCELED,
        can_be_canceled=False,
    )
    service = Mock(spec=AgentService)
    service.confirm_cancellation = AsyncMock(
        return_value=AgentResult(
            conversation_id=CONVERSATION_ID,
            action=AgentAction.REQUEST_CANCELLATION,
            answer="Order DEMO-1002 was canceled successfully.",
            sources=(),
            order=canceled_order,
            requires_confirmation=False,
        )
    )
    client = _create_client(service)

    response = client.post(
        "/agent/confirmations",
        json={
            "conversation_id": CONVERSATION_ID,
            "approved": True,
        },
    )

    assert response.status_code == 200
    assert response.json()["order"] == {
        "order_number": "DEMO-1002",
        "status": "canceled",
        "can_be_canceled": False,
    }
    assert response.json()["requires_confirmation"] is False
    service.confirm_cancellation.assert_awaited_once_with(
        conversation_id=CONVERSATION_ID,
        approved=True,
    )


def test_agent_confirmation_rejects_conversation_without_pending_action() -> None:
    service = Mock(spec=AgentService)
    service.confirm_cancellation = AsyncMock(
        side_effect=NoPendingCancellationError(
            "The conversation is not waiting for cancellation confirmation."
        )
    )
    client = _create_client(service)

    response = client.post(
        "/agent/confirmations",
        json={
            "conversation_id": CONVERSATION_ID,
            "approved": True,
        },
    )

    assert response.status_code == 409
    assert response.json() == {
        "detail": "The conversation is not waiting for cancellation confirmation."
    }
