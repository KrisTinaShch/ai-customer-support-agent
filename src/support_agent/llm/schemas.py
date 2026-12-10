from pydantic import BaseModel, Field


class ExtractedFact(BaseModel):
    text: str = Field(min_length=1)
    source_position: int = Field(ge=1)


class AnswerPlan(BaseModel):
    has_sufficient_context: bool
    facts: list[ExtractedFact] = Field(default_factory=list)
