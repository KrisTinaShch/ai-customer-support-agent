from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from support_agent.agent.nodes import AgentNodes
from support_agent.agent.routing import route_agent_action
from support_agent.agent.schemas import AgentAction
from support_agent.agent.state import AgentState


def build_agent_graph(
    nodes: AgentNodes,
) -> CompiledStateGraph:
    workflow = StateGraph(AgentState)

    workflow.add_node(
        "classify_request",
        nodes.classify_request,
    )

    workflow.add_edge(
        START,
        "classify_request",
    )

    workflow.add_conditional_edges(
        "classify_request",
        route_agent_action,
        {
            AgentAction.SEARCH_KNOWLEDGE: END,
            AgentAction.GET_ORDER: END,
            AgentAction.REQUEST_CANCELLATION: END,
            AgentAction.UNSUPPORTED: END,
        },
    )

    return workflow.compile()
