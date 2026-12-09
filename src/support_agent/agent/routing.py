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
