from support_agent.agent.router import AgentRouter
from support_agent.agent.schemas import AgentDecision
from support_agent.agent.state import AgentState


class AgentNodes:
    def __init__(
        self,
        router: AgentRouter,
    ) -> None:
        self.router = router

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
