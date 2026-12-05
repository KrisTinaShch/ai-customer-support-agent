from fastapi import APIRouter, HTTPException, status

from support_agent.api.dependencies import (
    RagAnswerServiceDependency,
)
from support_agent.llm.prompts import EmptyContextError
from support_agent.llm.citations import (
    InvalidCitationError,
    MissingCitationError,
)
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

    except (
        MissingCitationError,
        InvalidCitationError,
    ) as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The model returned invalid source citations.",
        ) from error

    sources = [
        ChatSourceResponse(
            position=source.position,
            chunk_id=source.chunk.chunk_id,
            document_title=source.chunk.document_title,
            section_title=source.chunk.section_title,
            content=source.chunk.content,
        )
        for source in result.sources
    ]

    return ChatAnswerResponse(
        answer=result.answer,
        sources=sources,
    )
