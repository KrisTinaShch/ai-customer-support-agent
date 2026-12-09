from typing import Protocol

from support_agent.agent.order_numbers import extract_order_number
from support_agent.agent.prompts import (
    ROUTER_SYSTEM_PROMPT,
    build_router_prompt,
)
from support_agent.agent.schemas import AgentDecision


class DecisionGenerator(Protocol):
    async def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[AgentDecision],
    ) -> AgentDecision: ...


class AgentRouter:
    def __init__(
        self,
        generator: DecisionGenerator,
    ) -> None:
        self.generator = generator

    async def decide(
        self,
        *,
        message: str,
    ) -> AgentDecision:
        user_prompt = build_router_prompt(message)

        decision = await self.generator.generate_structured(
            system_prompt=ROUTER_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=AgentDecision,
        )

        order_number = extract_order_number(message)

        return decision.model_copy(
            update={
                "order_number": order_number,
            }
        )
