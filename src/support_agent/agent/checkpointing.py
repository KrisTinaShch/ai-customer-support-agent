from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from psycopg.conninfo import make_conninfo

from support_agent.agent.schemas import (
    AgentAction,
    AgentDecision,
    CancellationApproval,
)
from support_agent.core.config import Settings
from support_agent.llm.citations import CitedSource
from support_agent.rag.schemas import (
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
)
from support_agent.schemas.order import OrderResponse, OrderStatus

CHECKPOINT_ALLOWED_TYPES: tuple[type, ...] = (
    AgentAction,
    AgentDecision,
    CancellationApproval,
    CitedSource,
    DocumentCategory,
    DocumentLanguage,
    KnowledgeChunk,
    OrderResponse,
    OrderStatus,
)


def create_checkpoint_serializer() -> JsonPlusSerializer:
    return JsonPlusSerializer(
        allowed_msgpack_modules=CHECKPOINT_ALLOWED_TYPES,
    )


def create_checkpoint_connection_info(settings: Settings) -> str:
    return make_conninfo(
        host=settings.postgres_host,
        port=settings.postgres_port,
        dbname=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password.get_secret_value(),
    )
