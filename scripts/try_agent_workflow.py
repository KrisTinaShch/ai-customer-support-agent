import asyncio
from uuid import uuid4

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from support_agent.services.product_answer import ProductAnswerService
from support_agent.services.product_catalog import ProductCatalogService
from support_agent.agent.checkpointing import create_checkpoint_serializer
from support_agent.agent.nodes import AgentNodes
from support_agent.agent.router import AgentRouter
from support_agent.agent.state import AgentState
from support_agent.agent.workflow import build_agent_graph
from support_agent.core.config import Settings
from support_agent.db.session import async_session_factory
from support_agent.llm.client import OllamaChatClient
from support_agent.llm.fact_extraction import FactExtractor
from support_agent.rag.embeddings import EmbeddingService
from support_agent.rag.qdrant import create_qdrant_client
from support_agent.rag.reranking import (
    CrossEncoderReranker,
    RerankingSearch,
)
from support_agent.rag.schemas import DocumentLanguage
from support_agent.rag.search import QdrantHybridSearch
from support_agent.services.order_cancellation import (
    OrderCancellationService,
)
from support_agent.services.order_lookup import OrderLookupService
from support_agent.services.rag_answer import RagAnswerService


async def main() -> None:
    settings = Settings()

    qdrant_client = create_qdrant_client()
    chat_client = OllamaChatClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
        temperature=settings.ollama_temperature,
        seed=settings.ollama_seed,
    )

    try:
        embedding_service = EmbeddingService()

        hybrid_search = QdrantHybridSearch(
            client=qdrant_client,
            embedding_service=embedding_service,
        )

        search_engine = RerankingSearch(
            search_engine=hybrid_search,
            reranker=CrossEncoderReranker(),
            candidate_limit=5,
        )

        fact_extractor = FactExtractor(
            generator=chat_client,
        )

        rag_answer_service = RagAnswerService(
            search_engine=search_engine,
            fact_extractor=fact_extractor,
            answer_generator=chat_client,
            result_limit=3,
        )

        router = AgentRouter(
            generator=chat_client,
        )

        nodes = AgentNodes(
            router=router,
            rag_answer_service=rag_answer_service,
            product_answer_service=ProductAnswerService(
                catalog_service=ProductCatalogService(
                    async_session_factory,
                ),
                answer_generator=chat_client,
            ),
            order_lookup_service=OrderLookupService(
                async_session_factory,
            ),
            order_cancellation_service=OrderCancellationService(
                async_session_factory,
            ),
        )

        checkpointer = InMemorySaver(
            serde=create_checkpoint_serializer(),
        )

        graph = build_agent_graph(
            nodes=nodes,
            checkpointer=checkpointer,
        )

        initial_state = AgentState(
            message="Cancel order DEMO-1002.",
            language=DocumentLanguage.ENGLISH,
        )

        config = {
            "configurable": {
                "thread_id": str(uuid4()),
            },
        }

        paused_state = await graph.ainvoke(
            initial_state,
            config=config,
        )

        interrupts = paused_state.get(
            "__interrupt__",
            (),
        )

        if interrupts:
            approval_request = interrupts[0].value

            print("\nHuman approval required:\n")
            print(approval_request["question"])

            user_answer = input("Approve cancellation? [y/N]: ")
            approved = user_answer.strip().lower() in {
                "y",
                "yes",
            }

            final_state = await graph.ainvoke(
                Command(
                    resume={
                        "approved": approved,
                    },
                ),
                config=config,
            )
        else:
            final_state = paused_state
    finally:
        await chat_client.close()
        qdrant_client.close()

    decision = final_state["decision"]

    print("\nFinal agent state:\n")
    print(f"Action: {decision.action.value}")
    print(f"Answer: {final_state['answer']}")
    print(f"Requires confirmation: {final_state['requires_confirmation']}")
    print("Sources:")

    for source in final_state["sources"]:
        print(f"- {source.chunk.document_title}: {source.chunk.section_title}")


if __name__ == "__main__":
    asyncio.run(main())
