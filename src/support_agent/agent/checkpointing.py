from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

from support_agent.agent.schemas import (
    AgentAction,
    AgentDecision,
    CancellationApproval,
)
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
