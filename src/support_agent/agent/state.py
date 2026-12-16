from typing import NotRequired, TypedDict

from support_agent.agent.schemas import AgentDecision
from support_agent.llm.citations import CitedSource
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.order import OrderResponse
from support_agent.schemas.product import ProductResponse


class AgentState(TypedDict):
    message: str
    language: DocumentLanguage
    decision: NotRequired[AgentDecision]
    answer: NotRequired[str]
    sources: NotRequired[tuple[CitedSource, ...]]
    order: NotRequired[OrderResponse]
    products: NotRequired[tuple[ProductResponse, ...]]
    requires_confirmation: NotRequired[bool]
