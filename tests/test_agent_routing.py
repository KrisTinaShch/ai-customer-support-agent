import pytest

from support_agent.agent.routing import (
    MissingAgentDecisionError,
    route_agent_action,
)
from support_agent.agent.schemas import AgentAction, AgentDecision
from support_agent.agent.state import AgentState
from support_agent.rag.schemas import DocumentLanguage


def test_route_agent_action_returns_decision_action() -> None:
    state = AgentState(
        message="Where is my order DEMO-1001?",
        language=DocumentLanguage.ENGLISH,
        decision=AgentDecision(
            action=AgentAction.GET_ORDER,
            order_number="DEMO-1001",
            routing_reason="The customer asks for the order status.",
        ),
    )

    assert route_agent_action(state) is AgentAction.GET_ORDER


def test_route_agent_action_requires_decision() -> None:
    state = AgentState(
        message="Where is my order DEMO-1001?",
        language=DocumentLanguage.ENGLISH,
    )

    with pytest.raises(
        MissingAgentDecisionError,
        match="Agent decision is missing",
    ):
        route_agent_action(state)
