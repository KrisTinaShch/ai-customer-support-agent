from pydantic import BaseModel, Field, field_validator

from support_agent.rag.schemas import DocumentLanguage


class ChatRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=1000,
    )
    language: DocumentLanguage

    @field_validator("question")
    @classmethod
    def clean_question(cls, value: str) -> str:
        cleaned_value = value.strip()

        if not cleaned_value:
            raise ValueError("Question must not be empty.")

        return cleaned_value


class ChatSourceResponse(BaseModel):
    position: int = Field(ge=1)
    chunk_id: str
    document_title: str
    section_title: str | None
    content: str


class ChatAnswerResponse(BaseModel):
    answer: str
    sources: list[ChatSourceResponse]
