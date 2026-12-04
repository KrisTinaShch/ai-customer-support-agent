from fastapi import APIRouter, HTTPException, status

from support_agent.api.dependencies import (
    RagAnswerServiceDependency,
)
from support_agent.llm.prompts import EmptyContextError
from support_agent.schemas.chat import (
    ChatAnswerResponse,
    ChatRequest,
    ChatSourceResponse,
)

router = APIRouter(
    prefix="/chat",
    tags=["chat"],
)


@router.post(
    "",
    response_model=ChatAnswerResponse,
)
async def answer_question(
    payload: ChatRequest,
    service: RagAnswerServiceDependency,
) -> ChatAnswerResponse:
    try:
        result = await service.answer(
            question=payload.question,
            language=payload.language,
        )
    except EmptyContextError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No relevant knowledge was found.",
        ) from error

    sources = [
        ChatSourceResponse(
            position=position,
            chunk_id=chunk.chunk_id,
            document_title=chunk.document_title,
            section_title=chunk.section_title,
            content=chunk.content,
        )
        for position, chunk in enumerate(
            result.sources,
            start=1,
        )
    ]

    return ChatAnswerResponse(
        answer=result.answer,
        sources=sources,
    )
