from support_agent.agent.router import AgentRouter
from support_agent.agent.schemas import AgentDecision
from support_agent.agent.state import AgentState
from support_agent.services.rag_answer import RagAnswerService


class AgentNodes:
    def __init__(
        self,
        router: AgentRouter,
        rag_answer_service: RagAnswerService,
    ) -> None:
        self.router = router
        self.rag_answer_service = rag_answer_service

    async def classify_request(
        self,
        state: AgentState,
    ) -> dict[str, AgentDecision]:
        decision = await self.router.decide(
            message=state["message"],
        )

        return {
            "decision": decision,
        }

    async def search_knowledge(
        self,
        state: AgentState,
    ) -> dict[str, object]:
        result = await self.rag_answer_service.answer(
            question=state["message"],
            language=state["language"],
        )

        return {
            "answer": result.answer,
            "sources": result.sources,
            "requires_confirmation": False,
        }
