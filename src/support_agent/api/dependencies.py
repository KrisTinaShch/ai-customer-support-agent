from typing import Annotated

from fastapi import Depends, Request

from support_agent.services.agent import AgentService
from support_agent.services.rag_answer import RagAnswerService


def get_agent_service(
    request: Request,
) -> AgentService:
    return request.app.state.agent_service


AgentServiceDependency = Annotated[
    AgentService,
    Depends(get_agent_service),
]


def get_rag_answer_service(
    request: Request,
) -> RagAnswerService:
    return request.app.state.rag_answer_service


RagAnswerServiceDependency = Annotated[
    RagAnswerService,
    Depends(get_rag_answer_service),
]
