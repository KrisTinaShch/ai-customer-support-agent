import asyncio

from support_agent.agent.nodes import AgentNodes
from support_agent.agent.router import AgentRouter
from support_agent.agent.state import AgentState
from support_agent.agent.workflow import build_agent_graph
from support_agent.core.config import Settings
from support_agent.llm.client import OllamaChatClient
from support_agent.rag.schemas import DocumentLanguage


async def main() -> None:
    settings = Settings()

    client = OllamaChatClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
        temperature=settings.ollama_temperature,
        seed=settings.ollama_seed,
    )
    router = AgentRouter(generator=client)
    nodes = AgentNodes(router=router)
    graph = build_agent_graph(nodes=nodes)

    initial_state = AgentState(
        message=("Where is order DEMO-1001? If it has not shipped, cancel it."),
        language=DocumentLanguage.ENGLISH,
    )

    try:
        final_state = await graph.ainvoke(initial_state)
    finally:
        await client.close()

    decision = final_state["decision"]

    print("\nFinal agent state:\n")
    print(f"Message: {final_state['message']}")
    print(f"Language: {final_state['language'].value}")
    print(f"Action: {decision.action.value}")
    print(f"Order number: {decision.order_number}")
    print(f"Reason: {decision.routing_reason}")


if __name__ == "__main__":
    asyncio.run(main())
