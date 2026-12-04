from typing import Annotated

from fastapi import Depends, Request

from support_agent.services.rag_answer import RagAnswerService


def get_rag_answer_service(
    request: Request,
) -> RagAnswerService:
    return request.app.state.rag_answer_service


RagAnswerServiceDependency = Annotated[
    RagAnswerService,
    Depends(get_rag_answer_service),
]
