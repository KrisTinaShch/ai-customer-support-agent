from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, Field

from support_agent.rag.schemas import DocumentLanguage


class ProductCategory(StrEnum):
    CAMERAS = "cameras"
    LENSES = "lenses"
    LIGHTING = "lighting"
    ACCESSORIES = "accessories"


class ProductSpec(BaseModel):
    label: str = Field(min_length=1)
    value: str = Field(min_length=1)


class ProductResponse(BaseModel):
    slug: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    brand: str = Field(min_length=1)
    category: ProductCategory
    language: DocumentLanguage

    name: str = Field(min_length=1)
    description: str = Field(min_length=1)

    price: Decimal = Field(ge=0)
    currency: str = Field(min_length=3, max_length=3)
    stock_quantity: int = Field(ge=0)

    image_key: str = Field(min_length=1)
    badge: str = Field(min_length=1)
    condition: str = Field(min_length=1)
    condition_details: str = Field(min_length=1)
    included: str = Field(min_length=1)
    compatibility: str = Field(min_length=1)
    warranty: str = Field(min_length=1)
    specs: list[ProductSpec]
