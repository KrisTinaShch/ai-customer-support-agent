from typing import Literal

from langgraph.graph import END

from support_agent.agent.schemas import AgentAction
from support_agent.agent.state import AgentState


class MissingAgentDecisionError(RuntimeError):
    pass


def route_agent_action(
    state: AgentState,
) -> AgentAction:
    decision = state.get("decision")

    if decision is None:
        raise MissingAgentDecisionError(
            "Agent decision is missing from the workflow state."
        )

    return decision.action


def route_cancellation_confirmation(
    state: AgentState,
) -> Literal["confirm_cancellation", "__end__"]:
    if state.get("requires_confirmation") is True:
        return "confirm_cancellation"

    return END
