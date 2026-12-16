import asyncio
from decimal import Decimal
from unittest.mock import AsyncMock, Mock

from support_agent.agent.nodes import AgentNodes
from support_agent.agent.router import AgentRouter
from support_agent.agent.schemas import AgentAction, AgentDecision
from support_agent.agent.state import AgentState
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.order import OrderResponse, OrderStatus
from support_agent.schemas.product import ProductCategory, ProductResponse
from support_agent.services.order_cancellation import OrderCancellationService
from support_agent.services.order_lookup import OrderLookupService
from support_agent.services.product_answer import ProductAnswer, ProductAnswerService
from support_agent.services.rag_answer import RagAnswer, RagAnswerService


def build_nodes(
    *,
    router: AgentRouter,
    rag_answer_service: RagAnswerService,
    order_lookup_service: OrderLookupService,
    product_answer_service: ProductAnswerService | None = None,
) -> AgentNodes:
    return AgentNodes(
        router=router,
        rag_answer_service=rag_answer_service,
        product_answer_service=product_answer_service
        or Mock(spec=ProductAnswerService),
        order_lookup_service=order_lookup_service,
        order_cancellation_service=Mock(spec=OrderCancellationService),
    )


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
        specs=[],
    )


def test_classify_request_returns_decision_update() -> None:
    decision = AgentDecision(
        action=AgentAction.GET_ORDER,
        order_number="DEMO-1001",
        routing_reason="The customer asks for the order status.",
    )
    router = Mock(spec=AgentRouter)
    router.decide = AsyncMock(return_value=decision)
    rag_answer_service = Mock(spec=RagAnswerService)
    order_lookup_service = Mock(spec=OrderLookupService)
    nodes = build_nodes(
        router=router,
        rag_answer_service=rag_answer_service,
        order_lookup_service=order_lookup_service,
    )
    state = AgentState(
        message="Where is my order DEMO-1001?",
        language=DocumentLanguage.ENGLISH,
    )

    update = asyncio.run(nodes.classify_request(state))

    assert update == {"decision": decision}
    router.decide.assert_awaited_once_with(
        message="Where is my order DEMO-1001?",
    )


def test_search_knowledge_returns_rag_answer_update() -> None:
    router = Mock(spec=AgentRouter)
    rag_answer_service = Mock(spec=RagAnswerService)
    order_lookup_service = Mock(spec=OrderLookupService)
    rag_answer_service.answer = AsyncMock(
        return_value=RagAnswer(
            answer="Products can be returned within 14 days. [Source 1]",
            sources=(),
        )
    )
    nodes = build_nodes(
        router=router,
        rag_answer_service=rag_answer_service,
        order_lookup_service=order_lookup_service,
    )
    state = AgentState(
        message="How long do I have to return a product?",
        language=DocumentLanguage.ENGLISH,
    )

    update = asyncio.run(nodes.search_knowledge(state))

    assert update == {
        "answer": "Products can be returned within 14 days. [Source 1]",
        "sources": (),
        "requires_confirmation": False,
    }
    rag_answer_service.answer.assert_awaited_once_with(
        question="How long do I have to return a product?",
        language=DocumentLanguage.ENGLISH,
    )


def test_search_products_returns_catalog_answer_update() -> None:
    product = make_product()
    router = Mock(spec=AgentRouter)
    rag_answer_service = Mock(spec=RagAnswerService)
    product_answer_service = Mock(spec=ProductAnswerService)
    product_answer_service.answer = AsyncMock(
        return_value=ProductAnswer(
            answer="Стативът струва 310 EUR и е в наличност.",
            products=(product,),
        )
    )
    nodes = build_nodes(
        router=router,
        rag_answer_service=rag_answer_service,
        product_answer_service=product_answer_service,
        order_lookup_service=Mock(spec=OrderLookupService),
    )
    state = AgentState(
        message="Колко струва Карбонов статив C42?",
        language=DocumentLanguage.BULGARIAN,
        decision=AgentDecision(
            action=AgentAction.SEARCH_PRODUCTS,
            product_query="Карбонов статив C42",
            routing_reason="The customer asks about a specific product.",
        ),
    )

    update = asyncio.run(nodes.search_products(state))

    assert update == {
        "answer": "Стативът струва 310 EUR и е в наличност.",
        "sources": (),
        "products": (product,),
        "requires_confirmation": False,
    }
    product_answer_service.answer.assert_awaited_once_with(
        question="Колко струва Карбонов статив C42?",
        product_query="Карбонов статив C42",
        language=DocumentLanguage.BULGARIAN,
    )


def test_search_products_asks_for_missing_product_query() -> None:
    product_answer_service = Mock(spec=ProductAnswerService)
    product_answer_service.answer = AsyncMock()
    nodes = build_nodes(
        router=Mock(spec=AgentRouter),
        rag_answer_service=Mock(spec=RagAnswerService),
        product_answer_service=product_answer_service,
        order_lookup_service=Mock(spec=OrderLookupService),
    )
    state = AgentState(
        message="Колко струва този продукт?",
        language=DocumentLanguage.BULGARIAN,
        decision=AgentDecision(
            action=AgentAction.SEARCH_PRODUCTS,
            product_query=None,
            routing_reason="The product name is missing.",
        ),
    )

    update = asyncio.run(nodes.search_products(state))

    assert update == {
        "answer": "Моля, посочете името или артикулния номер на продукта.",
        "sources": (),
        "requires_confirmation": False,
    }
    product_answer_service.answer.assert_not_awaited()


def test_get_order_returns_database_result() -> None:
    order = OrderResponse(
        order_number="DEMO-1001",
        status=OrderStatus.PENDING,
        can_be_canceled=True,
    )
    router = Mock(spec=AgentRouter)
    rag_answer_service = Mock(spec=RagAnswerService)
    order_lookup_service = Mock(spec=OrderLookupService)
    order_lookup_service.get_order = AsyncMock(return_value=order)
    nodes = build_nodes(
        router=router,
        rag_answer_service=rag_answer_service,
        order_lookup_service=order_lookup_service,
    )
    state = AgentState(
        message="Where is order DEMO-1001?",
        language=DocumentLanguage.ENGLISH,
        decision=AgentDecision(
            action=AgentAction.GET_ORDER,
            order_number="DEMO-1001",
            routing_reason="The customer asks for the order status.",
        ),
    )

    update = asyncio.run(nodes.get_order(state))

    assert update == {
        "answer": ('Order DEMO-1001 has status "pending". The order can be canceled.'),
        "sources": (),
        "order": order,
        "requires_confirmation": False,
    }
    order_lookup_service.get_order.assert_awaited_once_with("DEMO-1001")


def test_get_order_asks_for_missing_order_number() -> None:
    router = Mock(spec=AgentRouter)
    rag_answer_service = Mock(spec=RagAnswerService)
    order_lookup_service = Mock(spec=OrderLookupService)
    order_lookup_service.get_order = AsyncMock()
    nodes = build_nodes(
        router=router,
        rag_answer_service=rag_answer_service,
        order_lookup_service=order_lookup_service,
    )
    state = AgentState(
        message="Къде е поръчката ми?",
        language=DocumentLanguage.BULGARIAN,
        decision=AgentDecision(
            action=AgentAction.GET_ORDER,
            order_number=None,
            routing_reason="The customer did not provide an order number.",
        ),
    )

    update = asyncio.run(nodes.get_order(state))

    assert update == {
        "answer": "Моля, посочете номера на поръчката.",
        "sources": (),
        "requires_confirmation": False,
    }
    order_lookup_service.get_order.assert_not_awaited()


def test_get_order_reports_unknown_order() -> None:
    router = Mock(spec=AgentRouter)
    rag_answer_service = Mock(spec=RagAnswerService)
    order_lookup_service = Mock(spec=OrderLookupService)
    order_lookup_service.get_order = AsyncMock(return_value=None)
    nodes = build_nodes(
        router=router,
        rag_answer_service=rag_answer_service,
        order_lookup_service=order_lookup_service,
    )
    state = AgentState(
        message="Where is order DEMO-9999?",
        language=DocumentLanguage.ENGLISH,
        decision=AgentDecision(
            action=AgentAction.GET_ORDER,
            order_number="DEMO-9999",
            routing_reason="The customer asks for the order status.",
        ),
    )

    update = asyncio.run(nodes.get_order(state))

    assert update == {
        "answer": "Order DEMO-9999 was not found.",
        "sources": (),
        "requires_confirmation": False,
    }
    order_lookup_service.get_order.assert_awaited_once_with("DEMO-9999")


def test_request_cancellation_requires_confirmation_for_cancelable_order() -> None:
    order = OrderResponse(
        order_number="DEMO-1002",
        status=OrderStatus.PROCESSING,
        can_be_canceled=True,
    )
    router = Mock(spec=AgentRouter)
    rag_answer_service = Mock(spec=RagAnswerService)
    order_lookup_service = Mock(spec=OrderLookupService)
    order_lookup_service.get_order = AsyncMock(return_value=order)
    nodes = build_nodes(
        router=router,
        rag_answer_service=rag_answer_service,
        order_lookup_service=order_lookup_service,
    )
    state = AgentState(
        message="Cancel order DEMO-1002.",
        language=DocumentLanguage.ENGLISH,
        decision=AgentDecision(
            action=AgentAction.REQUEST_CANCELLATION,
            order_number="DEMO-1002",
            routing_reason="The customer asks to cancel the order.",
        ),
    )

    update = asyncio.run(nodes.request_cancellation(state))

    assert update == {
        "answer": ("Order DEMO-1002 can be canceled. Do you confirm the cancellation?"),
        "sources": (),
        "order": order,
        "requires_confirmation": True,
    }
    order_lookup_service.get_order.assert_awaited_once_with("DEMO-1002")


def test_request_cancellation_rejects_non_cancelable_order() -> None:
    order = OrderResponse(
        order_number="DEMO-1003",
        status=OrderStatus.SHIPPED,
        can_be_canceled=False,
    )
    router = Mock(spec=AgentRouter)
    rag_answer_service = Mock(spec=RagAnswerService)
    order_lookup_service = Mock(spec=OrderLookupService)
    order_lookup_service.get_order = AsyncMock(return_value=order)
    nodes = build_nodes(
        router=router,
        rag_answer_service=rag_answer_service,
        order_lookup_service=order_lookup_service,
    )
    state = AgentState(
        message="Cancel order DEMO-1003.",
        language=DocumentLanguage.ENGLISH,
        decision=AgentDecision(
            action=AgentAction.REQUEST_CANCELLATION,
            order_number="DEMO-1003",
            routing_reason="The customer asks to cancel the order.",
        ),
    )

    update = asyncio.run(nodes.request_cancellation(state))

    assert update == {
        "answer": ('Order DEMO-1003 has status "shipped" and cannot be canceled.'),
        "sources": (),
        "order": order,
        "requires_confirmation": False,
    }
    order_lookup_service.get_order.assert_awaited_once_with("DEMO-1003")


def test_request_cancellation_asks_for_missing_order_number() -> None:
    router = Mock(spec=AgentRouter)
    rag_answer_service = Mock(spec=RagAnswerService)
    order_lookup_service = Mock(spec=OrderLookupService)
    order_lookup_service.get_order = AsyncMock()
    nodes = build_nodes(
        router=router,
        rag_answer_service=rag_answer_service,
        order_lookup_service=order_lookup_service,
    )
    state = AgentState(
        message="Откажете поръчката ми.",
        language=DocumentLanguage.BULGARIAN,
        decision=AgentDecision(
            action=AgentAction.REQUEST_CANCELLATION,
            order_number=None,
            routing_reason="The customer did not provide an order number.",
        ),
    )

    update = asyncio.run(nodes.request_cancellation(state))

    assert update == {
        "answer": ("Моля, посочете номера на поръчката, която искате да отмените."),
        "sources": (),
        "requires_confirmation": False,
    }
    order_lookup_service.get_order.assert_not_awaited()


def test_unsupported_returns_scoped_help_message() -> None:
    nodes = build_nodes(
        router=Mock(spec=AgentRouter),
        rag_answer_service=Mock(spec=RagAnswerService),
        order_lookup_service=Mock(spec=OrderLookupService),
    )
    state = AgentState(
        message="Write a Python web scraper.",
        language=DocumentLanguage.ENGLISH,
    )

    update = asyncio.run(nodes.unsupported(state))

    assert update == {
        "answer": (
            "I can help with store policies, order status, and order cancellation."
        ),
        "sources": (),
        "requires_confirmation": False,
    }
