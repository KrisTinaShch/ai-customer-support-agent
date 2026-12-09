from typing import NotRequired, TypedDict

from support_agent.agent.schemas import AgentDecision
from support_agent.llm.citations import CitedSource
from support_agent.rag.schemas import DocumentLanguage


class AgentState(TypedDict):
    message: str
    language: DocumentLanguage
    decision: NotRequired[AgentDecision]
    answer: NotRequired[str]
    sources: NotRequired[tuple[CitedSource, ...]]
    requires_confirmation: NotRequired[bool]
