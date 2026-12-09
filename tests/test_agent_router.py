import asyncio
from unittest.mock import AsyncMock, Mock

import pytest

from support_agent.agent.prompts import ROUTER_SYSTEM_PROMPT
from support_agent.agent.router import AgentRouter, DecisionGenerator
from support_agent.agent.schemas import AgentAction, AgentDecision


def test_agent_router_returns_structured_decision() -> None:
    model_decision = AgentDecision(
        action=AgentAction.GET_ORDER,
        order_number=None,
        routing_reason="The customer asks for the order status.",
    )
    generator = Mock(spec=DecisionGenerator)
    generator.generate_structured = AsyncMock(
        return_value=model_decision,
    )
    router = AgentRouter(generator=generator)

    result = asyncio.run(
        router.decide(
            message="Where is my order DEMO-1001?",
        )
    )

    assert result.action is AgentAction.GET_ORDER
    assert result.order_number == "DEMO-1001"
    assert result.routing_reason == model_decision.routing_reason
    generator.generate_structured.assert_awaited_once_with(
        system_prompt=ROUTER_SYSTEM_PROMPT,
        user_prompt=("Customer message:\nWhere is my order DEMO-1001?"),
        response_model=AgentDecision,
    )


def test_agent_router_discards_order_number_missing_from_message() -> None:
    model_decision = AgentDecision(
        action=AgentAction.REQUEST_CANCELLATION,
        order_number="DEMO-9999",
        routing_reason="The customer asks to cancel an order.",
    )
    generator = Mock(spec=DecisionGenerator)
    generator.generate_structured = AsyncMock(
        return_value=model_decision,
    )
    router = AgentRouter(generator=generator)

    result = asyncio.run(
        router.decide(
            message="Cancel my order.",
        )
    )

    assert result.order_number is None


def test_agent_router_rejects_empty_message() -> None:
    generator = Mock(spec=DecisionGenerator)
    generator.generate_structured = AsyncMock()
    router = AgentRouter(generator=generator)

    with pytest.raises(
        ValueError,
        match="Customer message must not be empty",
    ):
        asyncio.run(router.decide(message="   "))

    generator.generate_structured.assert_not_awaited()
