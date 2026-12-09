import asyncio
from unittest.mock import AsyncMock, Mock

from support_agent.agent.nodes import AgentNodes
from support_agent.agent.router import AgentRouter
from support_agent.agent.schemas import AgentAction, AgentDecision
from support_agent.agent.state import AgentState
from support_agent.rag.schemas import DocumentLanguage


def test_classify_request_returns_decision_update() -> None:
    decision = AgentDecision(
        action=AgentAction.GET_ORDER,
        order_number="DEMO-1001",
        routing_reason="The customer asks for the order status.",
    )
    router = Mock(spec=AgentRouter)
    router.decide = AsyncMock(return_value=decision)
    nodes = AgentNodes(router=router)
    state = AgentState(
        message="Where is my order DEMO-1001?",
        language=DocumentLanguage.ENGLISH,
    )

    update = asyncio.run(nodes.classify_request(state))

    assert update == {"decision": decision}
    router.decide.assert_awaited_once_with(
        message="Where is my order DEMO-1001?",
    )
