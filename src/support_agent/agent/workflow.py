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

    workflow.add_node(
        "search_knowledge",
        nodes.search_knowledge,
    )

    workflow.add_node(
        "get_order",
        nodes.get_order,
    )

    workflow.add_node(
        "request_cancellation",
        nodes.request_cancellation,
    )

    workflow.add_edge(
        START,
        "classify_request",
    )

    workflow.add_conditional_edges(
        "classify_request",
        route_agent_action,
        {
            AgentAction.SEARCH_KNOWLEDGE: "search_knowledge",
            AgentAction.GET_ORDER: "get_order",
            AgentAction.REQUEST_CANCELLATION: "request_cancellation",
            AgentAction.UNSUPPORTED: END,
        },
    )

    workflow.add_edge(
        "search_knowledge",
        END,
    )

    workflow.add_edge(
        "get_order",
        END,
    )

    workflow.add_edge(
        "request_cancellation",
        END,
    )

    return workflow.compile()
