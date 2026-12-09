import asyncio
from unittest.mock import AsyncMock, Mock

import pytest

from support_agent.agent.nodes import AgentNodes
from support_agent.agent.router import AgentRouter
from support_agent.agent.schemas import AgentAction, AgentDecision
from support_agent.agent.state import AgentState
from support_agent.agent.workflow import build_agent_graph
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.order import OrderResponse, OrderStatus
from support_agent.services.order_lookup import OrderLookupService
from support_agent.services.rag_answer import RagAnswer, RagAnswerService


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
        routing_reason="Test routing decision.",
    )
    router = Mock(spec=AgentRouter)
    router.decide = AsyncMock(return_value=decision)
    rag_answer_service = Mock(spec=RagAnswerService)
    rag_answer_service.answer = AsyncMock(
        return_value=RagAnswer(
            answer="Knowledge-base answer. [Source 1]",
            sources=(),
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
    graph = build_agent_graph(
        nodes=AgentNodes(
            router=router,
            rag_answer_service=rag_answer_service,
            order_lookup_service=order_lookup_service,
        ),
    )
    initial_state = AgentState(
        message="Test customer message",
        language=DocumentLanguage.ENGLISH,
    )

    result = asyncio.run(graph.ainvoke(initial_state))

    assert result["message"] == initial_state["message"]
    assert result["language"] is DocumentLanguage.ENGLISH
    assert result["decision"] == decision
    router.decide.assert_awaited_once_with(
        message="Test customer message",
    )

    if action is AgentAction.SEARCH_KNOWLEDGE:
        assert result["answer"] == "Knowledge-base answer. [Source 1]"
        assert result["sources"] == ()
        assert result["requires_confirmation"] is False
        rag_answer_service.answer.assert_awaited_once_with(
            question="Test customer message",
            language=DocumentLanguage.ENGLISH,
        )
        order_lookup_service.get_order.assert_not_awaited()
    elif action is AgentAction.GET_ORDER:
        assert result["answer"] == (
            'Order DEMO-1001 has status "pending". The order can be canceled.'
        )
        assert result["sources"] == ()
        assert result["order"].order_number == "DEMO-1001"
        assert result["requires_confirmation"] is False
        rag_answer_service.answer.assert_not_awaited()
        order_lookup_service.get_order.assert_awaited_once_with("DEMO-1001")
    elif action is AgentAction.REQUEST_CANCELLATION:
        assert result["answer"] == (
            "Order DEMO-1001 can be canceled. Do you confirm the cancellation?"
        )
        assert result["sources"] == ()
        assert result["order"].order_number == "DEMO-1001"
        assert result["requires_confirmation"] is True
        rag_answer_service.answer.assert_not_awaited()
        order_lookup_service.get_order.assert_awaited_once_with("DEMO-1001")
    else:
        assert "answer" not in result
        assert "sources" not in result
        rag_answer_service.answer.assert_not_awaited()
