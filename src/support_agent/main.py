from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from support_agent.agent.checkpointing import (
    create_checkpoint_connection_info,
    create_checkpoint_serializer,
)
from support_agent.agent.nodes import AgentNodes
from support_agent.agent.router import AgentRouter
from support_agent.agent.workflow import build_agent_graph
from support_agent.api.agent import router as agent_api_router
from support_agent.api.chat import router as chat_router
from support_agent.api.orders import router as orders_router
from support_agent.api.products import router as products_router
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
from support_agent.rag.search import QdrantHybridSearch
from support_agent.services.agent import AgentService
from support_agent.services.order_cancellation import OrderCancellationService
from support_agent.services.order_lookup import OrderLookupService
from support_agent.services.product_answer import ProductAnswerService
from support_agent.services.product_catalog import ProductCatalogService
from support_agent.services.rag_answer import RagAnswerService


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:
    settings = Settings()

    qdrant_client = create_qdrant_client()
    chat_client = OllamaChatClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
        temperature=settings.ollama_temperature,
        seed=settings.ollama_seed,
    )
    fact_extractor = FactExtractor(
        generator=chat_client,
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

        rag_answer_service = RagAnswerService(
            search_engine=search_engine,
            fact_extractor=fact_extractor,
            answer_generator=chat_client,
            result_limit=3,
        )

        product_catalog_service = ProductCatalogService(
            async_session_factory,
        )

        product_answer_service = ProductAnswerService(
            catalog_service=product_catalog_service,
            answer_generator=chat_client,
        )

        app.state.rag_answer_service = rag_answer_service

        agent_nodes = AgentNodes(
            router=AgentRouter(
                generator=chat_client,
            ),
            rag_answer_service=rag_answer_service,
            product_answer_service=product_answer_service,
            order_lookup_service=OrderLookupService(
                async_session_factory,
            ),
            order_cancellation_service=OrderCancellationService(
                async_session_factory,
            ),
        )

        async with AsyncPostgresSaver.from_conn_string(
            create_checkpoint_connection_info(settings),
            serde=create_checkpoint_serializer(),
        ) as checkpointer:
            await checkpointer.setup()

            agent_graph = build_agent_graph(
                nodes=agent_nodes,
                checkpointer=checkpointer,
            )

            app.state.agent_service = AgentService(
                graph=agent_graph,
            )

            yield
    finally:
        await chat_client.close()
        qdrant_client.close()


app = FastAPI(
    title="AI Customer Support Agent API",
    description="API for an e-commerce support agent",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(orders_router)
app.include_router(products_router)
app.include_router(chat_router)
app.include_router(agent_api_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "customer-support-api",
    }
