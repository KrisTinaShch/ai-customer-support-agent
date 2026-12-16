from fastapi import APIRouter, HTTPException, status

from support_agent.api.dependencies import AgentServiceDependency
from support_agent.schemas.agent import (
    AgentConfirmationRequest,
    AgentMessageRequest,
    AgentResponse,
    AgentSourceResponse,
)
from support_agent.services.agent import (
    AgentResult,
    NoPendingCancellationError,
)

router = APIRouter(
    prefix="/agent",
    tags=["agent"],
)


def _build_response(
    result: AgentResult,
) -> AgentResponse:
    sources = [
        AgentSourceResponse(
            position=source.position,
            chunk_id=source.chunk.chunk_id,
            document_title=source.chunk.document_title,
            section_title=source.chunk.section_title,
            content=source.chunk.content,
        )
        for source in result.sources
    ]

    return AgentResponse(
        conversation_id=result.conversation_id,
        action=result.action,
        answer=result.answer,
        sources=sources,
        order=result.order,
        products=list(result.products),
        requires_confirmation=result.requires_confirmation,
    )


@router.post(
    "/messages",
    response_model=AgentResponse,
)
async def send_message(
    payload: AgentMessageRequest,
    service: AgentServiceDependency,
) -> AgentResponse:
    result = await service.send_message(
        message=payload.message,
        language=payload.language,
    )

    return _build_response(result)


@router.post(
    "/confirmations",
    response_model=AgentResponse,
)
async def confirm_cancellation(
    payload: AgentConfirmationRequest,
    service: AgentServiceDependency,
) -> AgentResponse:
    try:
        result = await service.confirm_cancellation(
            conversation_id=str(payload.conversation_id),
            approved=payload.approved,
        )
    except NoPendingCancellationError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error

    return _build_response(result)
