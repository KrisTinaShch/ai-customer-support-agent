from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from support_agent.agent.schemas import AgentAction
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.order import OrderResponse
from support_agent.schemas.product import ProductResponse


class AgentMessageRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=1000,
    )
    language: DocumentLanguage

    @field_validator("message")
    @classmethod
    def clean_message(cls, value: str) -> str:
        cleaned_value = value.strip()

        if not cleaned_value:
            raise ValueError("Message must not be empty.")

        return cleaned_value


class AgentConfirmationRequest(BaseModel):
    conversation_id: UUID
    approved: bool


class AgentSourceResponse(BaseModel):
    position: int = Field(ge=1)
    chunk_id: str
    document_title: str
    section_title: str | None
    content: str


class AgentResponse(BaseModel):
    conversation_id: UUID
    action: AgentAction
    answer: str
    sources: list[AgentSourceResponse]
    order: OrderResponse | None = None
    products: list[ProductResponse] = Field(default_factory=list)
    requires_confirmation: bool = False
