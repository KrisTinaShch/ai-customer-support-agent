import asyncio
from unittest.mock import AsyncMock, Mock

from support_agent.agent.nodes import AgentNodes
from support_agent.agent.router import AgentRouter
from support_agent.agent.schemas import AgentAction, AgentDecision
from support_agent.agent.state import AgentState
from support_agent.rag.schemas import DocumentLanguage
from support_agent.services.rag_answer import RagAnswer, RagAnswerService


def test_classify_request_returns_decision_update() -> None:
    decision = AgentDecision(
        action=AgentAction.GET_ORDER,
        order_number="DEMO-1001",
        routing_reason="The customer asks for the order status.",
    )
    router = Mock(spec=AgentRouter)
    router.decide = AsyncMock(return_value=decision)
    rag_answer_service = Mock(spec=RagAnswerService)
    nodes = AgentNodes(
        router=router,
        rag_answer_service=rag_answer_service,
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
    rag_answer_service.answer = AsyncMock(
        return_value=RagAnswer(
            answer="Products can be returned within 14 days. [Source 1]",
            sources=(),
        )
    )
    nodes = AgentNodes(
        router=router,
        rag_answer_service=rag_answer_service,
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
