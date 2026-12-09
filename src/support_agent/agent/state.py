from typing import NotRequired, TypedDict

from support_agent.agent.schemas import AgentDecision
from support_agent.llm.citations import CitedSource
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.order import OrderResponse


class AgentState(TypedDict):
    message: str
    language: DocumentLanguage
    decision: NotRequired[AgentDecision]
    answer: NotRequired[str]
    sources: NotRequired[tuple[CitedSource, ...]]
    order: NotRequired[OrderResponse]
    requires_confirmation: NotRequired[bool]
