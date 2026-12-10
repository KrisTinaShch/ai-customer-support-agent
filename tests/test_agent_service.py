import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command

from support_agent.agent.schemas import AgentAction, AgentDecision
from support_agent.agent.state import AgentState
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.order import OrderResponse, OrderStatus
from support_agent.services.agent import (
    AgentResult,
    AgentService,
    NoPendingCancellationError,
)


def test_send_message_runs_graph_for_conversation() -> None:
    state = AgentState(
        message="Where is order DEMO-1003?",
        language=DocumentLanguage.ENGLISH,
        decision=AgentDecision(
            action=AgentAction.GET_ORDER,
            order_number="DEMO-1003",
            routing_reason="The customer asks for the order status.",
        ),
        answer='Order DEMO-1003 has status "shipped".',
        sources=(),
        order=OrderResponse(
            order_number="DEMO-1003",
            status=OrderStatus.SHIPPED,
            can_be_canceled=False,
        ),
        requires_confirmation=False,
    )
    graph = Mock(spec=CompiledStateGraph)
    graph.ainvoke = AsyncMock(return_value=state)
    service = AgentService(graph)

    result = asyncio.run(
        service.send_message(
            message="Where is order DEMO-1003?",
            language=DocumentLanguage.ENGLISH,
            conversation_id="conversation-1",
        )
    )

    assert result == AgentResult(
        conversation_id="conversation-1",
        action=AgentAction.GET_ORDER,
        answer='Order DEMO-1003 has status "shipped".',
        sources=(),
        order=state["order"],
        requires_confirmation=False,
    )
    graph.ainvoke.assert_awaited_once_with(
        AgentState(
            message="Where is order DEMO-1003?",
            language=DocumentLanguage.ENGLISH,
        ),
        config={
            "configurable": {
                "thread_id": "conversation-1",
            },
        },
    )


def test_confirm_cancellation_resumes_pending_graph() -> None:
    state = AgentState(
        message="Cancel order DEMO-1002.",
        language=DocumentLanguage.ENGLISH,
        decision=AgentDecision(
            action=AgentAction.REQUEST_CANCELLATION,
            order_number="DEMO-1002",
            routing_reason="The customer asks to cancel the order.",
        ),
        answer="Order DEMO-1002 was canceled successfully.",
        sources=(),
        order=OrderResponse(
            order_number="DEMO-1002",
            status=OrderStatus.CANCELED,
            can_be_canceled=False,
        ),
        requires_confirmation=False,
    )
    pending_interrupt = SimpleNamespace(
        value={
            "action": "cancel_order",
            "order_number": "DEMO-1002",
        }
    )
    snapshot = SimpleNamespace(
        tasks=(SimpleNamespace(interrupts=(pending_interrupt,)),)
    )
    graph = Mock(spec=CompiledStateGraph)
    graph.aget_state = AsyncMock(return_value=snapshot)
    graph.ainvoke = AsyncMock(return_value=state)
    service = AgentService(graph)

    result = asyncio.run(
        service.confirm_cancellation(
            conversation_id="conversation-2",
            approved=True,
        )
    )

    assert result.order is not None
    assert result.order.status is OrderStatus.CANCELED
    command = graph.ainvoke.await_args.args[0]
    assert isinstance(command, Command)
    assert command.resume == {"approved": True}
    assert graph.ainvoke.await_args.kwargs["config"] == {
        "configurable": {
            "thread_id": "conversation-2",
        },
    }


def test_confirm_cancellation_rejects_conversation_without_interrupt() -> None:
    graph = Mock(spec=CompiledStateGraph)
    graph.aget_state = AsyncMock(
        return_value=SimpleNamespace(tasks=()),
    )
    graph.ainvoke = AsyncMock()
    service = AgentService(graph)

    with pytest.raises(
        NoPendingCancellationError,
        match="not waiting for cancellation confirmation",
    ):
        asyncio.run(
            service.confirm_cancellation(
                conversation_id="conversation-without-interrupt",
                approved=True,
            )
        )

    graph.ainvoke.assert_not_awaited()
