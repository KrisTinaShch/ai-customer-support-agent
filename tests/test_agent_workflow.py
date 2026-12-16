import asyncio
from typing import cast
from unittest.mock import AsyncMock, Mock

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command

from support_agent.agent.checkpointing import create_checkpoint_serializer
from support_agent.agent.nodes import AgentNodes
from support_agent.agent.router import AgentRouter
from support_agent.agent.schemas import (
    AgentAction,
    AgentDecision,
    CancellationApproval,
)
from support_agent.agent.state import AgentState
from support_agent.agent.workflow import build_agent_graph
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.order import OrderResponse, OrderStatus
from support_agent.services.order_cancellation import OrderCancellationService
from support_agent.services.order_lookup import OrderLookupService
from support_agent.services.product_answer import ProductAnswer, ProductAnswerService
from support_agent.services.rag_answer import RagAnswer, RagAnswerService


def build_test_graph(
    decision: AgentDecision,
) -> tuple[CompiledStateGraph, Mock, Mock, Mock, Mock, Mock]:
    router = Mock(spec=AgentRouter)
    router.decide = AsyncMock(return_value=decision)

    rag_answer_service = Mock(spec=RagAnswerService)
    rag_answer_service.answer = AsyncMock(
        return_value=RagAnswer(
            answer="Knowledge-base answer. [Source 1]",
            sources=(),
        )
    )

    product_answer_service = Mock(spec=ProductAnswerService)
    product_answer_service.answer = AsyncMock(
        return_value=ProductAnswer(
            answer="Product catalog answer.",
            products=(),
        )
    )

    order_lookup_service = Mock(spec=OrderLookupService)
    order_lookup_service.get_order = AsyncMock(
        return_value=OrderResponse(
            order_number="DEMO-1001",
            status=OrderStatus.PENDING,
            can_be_canceled=True,
        )
    )

    order_cancellation_service = Mock(spec=OrderCancellationService)
    order_cancellation_service.cancel = AsyncMock(
        return_value=OrderResponse(
            order_number="DEMO-1001",
            status=OrderStatus.CANCELED,
            can_be_canceled=False,
        )
    )

    graph = build_agent_graph(
        nodes=AgentNodes(
            router=router,
            rag_answer_service=rag_answer_service,
            product_answer_service=product_answer_service,
            order_lookup_service=order_lookup_service,
            order_cancellation_service=order_cancellation_service,
        ),
        checkpointer=InMemorySaver(
            serde=create_checkpoint_serializer(),
        ),
    )

    return (
        graph,
        router,
        rag_answer_service,
        product_answer_service,
        order_lookup_service,
        order_cancellation_service,
    )


@pytest.mark.parametrize("action", list(AgentAction))
def test_agent_graph_routes_every_supported_action(
    action: AgentAction,
) -> None:
    decision = AgentDecision(
        action=action,
        order_number=(
            "DEMO-1001"
            if action
            in {
                AgentAction.GET_ORDER,
                AgentAction.REQUEST_CANCELLATION,
            }
            else None
        ),
        product_query=(
            "Carbon Travel Tripod C42"
            if action is AgentAction.SEARCH_PRODUCTS
            else None
        ),
        routing_reason="Test routing decision.",
    )
    (
        graph,
        router,
        rag_answer_service,
        product_answer_service,
        order_lookup_service,
        order_cancellation_service,
    ) = build_test_graph(decision)
    initial_state = AgentState(
        message="Test customer message",
        language=DocumentLanguage.ENGLISH,
    )
    config = {
        "configurable": {
            "thread_id": f"routing-{action.value}",
        }
    }

    result = asyncio.run(
        graph.ainvoke(
            initial_state,
            config=config,
        )
    )

    assert result["message"] == initial_state["message"]
    assert result["language"] is DocumentLanguage.ENGLISH
    assert result["decision"] == decision
    router.decide.assert_awaited_once_with(
        message="Test customer message",
    )

    if action is AgentAction.SEARCH_KNOWLEDGE:
        assert result["answer"] == "Knowledge-base answer. [Source 1]"
        assert result["requires_confirmation"] is False
        rag_answer_service.answer.assert_awaited_once()
        product_answer_service.answer.assert_not_awaited()
        order_lookup_service.get_order.assert_not_awaited()
    elif action is AgentAction.SEARCH_PRODUCTS:
        assert result["answer"] == "Product catalog answer."
        assert result["requires_confirmation"] is False
        rag_answer_service.answer.assert_not_awaited()
        product_answer_service.answer.assert_awaited_once_with(
            question="Test customer message",
            product_query="Carbon Travel Tripod C42",
            language=DocumentLanguage.ENGLISH,
        )
        order_lookup_service.get_order.assert_not_awaited()
    elif action is AgentAction.GET_ORDER:
        assert result["order"].order_number == "DEMO-1001"
        assert result["requires_confirmation"] is False
        rag_answer_service.answer.assert_not_awaited()
        order_lookup_service.get_order.assert_awaited_once_with("DEMO-1001")
    elif action is AgentAction.REQUEST_CANCELLATION:
        assert result["order"].order_number == "DEMO-1001"
        assert result["requires_confirmation"] is True
        assert result["__interrupt__"][0].value == {
            "action": "cancel_order",
            "order_number": "DEMO-1001",
            "question": "Do you confirm cancellation of order DEMO-1001?",
        }
        assert (
            result["__interrupt__"][0].response_schema
            == CancellationApproval.model_json_schema()
        )
        order_cancellation_service.cancel.assert_not_awaited()
    else:
        assert result["answer"] == (
            "I can help with store policies, order status, and order cancellation."
        )
        assert result["requires_confirmation"] is False
        assert "__interrupt__" not in result
        rag_answer_service.answer.assert_not_awaited()
        order_lookup_service.get_order.assert_not_awaited()


def test_agent_graph_cancels_order_after_approval() -> None:
    decision = AgentDecision(
        action=AgentAction.REQUEST_CANCELLATION,
        order_number="DEMO-1001",
        routing_reason="The customer asks to cancel the order.",
    )
    graph, _, _, _, _, order_cancellation_service = build_test_graph(decision)
    config = {
        "configurable": {
            "thread_id": "approve-cancellation",
        }
    }

    async def run_workflow() -> dict[str, object]:
        await graph.ainvoke(
            AgentState(
                message="Cancel order DEMO-1001.",
                language=DocumentLanguage.ENGLISH,
            ),
            config=config,
        )

        return await graph.ainvoke(
            Command(resume={"approved": True}),
            config=config,
        )

    result = asyncio.run(run_workflow())

    assert result["answer"] == "Order DEMO-1001 was canceled successfully."
    assert result["order"].status is OrderStatus.CANCELED
    assert result["requires_confirmation"] is False
    order_cancellation_service.cancel.assert_awaited_once_with(
        "DEMO-1001",
        confirmed=True,
    )


def test_agent_graph_keeps_bulgarian_after_checkpoint_resume() -> None:
    decision = AgentDecision(
        action=AgentAction.REQUEST_CANCELLATION,
        order_number="DEMO-1001",
        routing_reason="The customer asks to cancel the order.",
    )
    graph, _, _, _, _, order_cancellation_service = build_test_graph(decision)
    config = {
        "configurable": {
            "thread_id": "approve-cancellation-bg",
        }
    }

    async def run_workflow() -> dict[str, object]:
        initial_result = await graph.ainvoke(
            AgentState(
                message="Откажете поръчка DEMO-1001.",
                language=cast(DocumentLanguage, "bg"),
            ),
            config=config,
        )

        assert initial_result["answer"] == (
            "Поръчка DEMO-1001 може да бъде отменена. Потвърждавате ли отмяната?"
        )

        return await graph.ainvoke(
            Command(resume={"approved": True}),
            config=config,
        )

    result = asyncio.run(run_workflow())

    assert result["answer"] == "Поръчка DEMO-1001 беше отменена успешно."
    assert result["requires_confirmation"] is False
    order_cancellation_service.cancel.assert_awaited_once_with(
        "DEMO-1001",
        confirmed=True,
    )


def test_agent_graph_does_not_cancel_order_after_rejection() -> None:
    decision = AgentDecision(
        action=AgentAction.REQUEST_CANCELLATION,
        order_number="DEMO-1001",
        routing_reason="The customer asks to cancel the order.",
    )
    graph, _, _, _, _, order_cancellation_service = build_test_graph(decision)
    config = {
        "configurable": {
            "thread_id": "reject-cancellation",
        }
    }

    async def run_workflow() -> dict[str, object]:
        await graph.ainvoke(
            AgentState(
                message="Cancel order DEMO-1001.",
                language=DocumentLanguage.ENGLISH,
            ),
            config=config,
        )

        return await graph.ainvoke(
            Command(resume={"approved": False}),
            config=config,
        )

    result = asyncio.run(run_workflow())

    assert result["answer"] == "Order DEMO-1001 was not canceled."
    assert result["order"].status is OrderStatus.PENDING
    assert result["requires_confirmation"] is False
    order_cancellation_service.cancel.assert_not_awaited()
