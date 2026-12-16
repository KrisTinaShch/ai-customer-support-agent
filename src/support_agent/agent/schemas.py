from enum import StrEnum

from pydantic import BaseModel, Field


class AgentAction(StrEnum):
    SEARCH_KNOWLEDGE = "search_knowledge"
    SEARCH_PRODUCTS = "search_products"
    GET_ORDER = "get_order"
    REQUEST_CANCELLATION = "request_cancellation"
    UNSUPPORTED = "unsupported"


class AgentDecision(BaseModel):
    action: AgentAction
    order_number: str | None = Field(
        default=None,
        min_length=1,
    )
    product_query: str | None = Field(
        default=None,
        min_length=1,
    )
    routing_reason: str = Field(min_length=1)


class CancellationApproval(BaseModel):
    approved: bool
