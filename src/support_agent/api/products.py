from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from support_agent.db.session import get_db_session
from support_agent.rag.schemas import DocumentLanguage
from support_agent.repositories.product import (
    get_product_by_slug,
    list_products,
)
from support_agent.schemas.product import ProductCategory, ProductResponse
from support_agent.services.product_catalog import build_product_response

router = APIRouter(
    prefix="/products",
    tags=["products"],
)

DatabaseSession = Annotated[AsyncSession, Depends(get_db_session)]
LanguageQuery = Annotated[DocumentLanguage, Query()]
CategoryQuery = Annotated[ProductCategory | None, Query()]


@router.get("", response_model=list[ProductResponse])
async def get_products(
    session: DatabaseSession,
    language: LanguageQuery = DocumentLanguage.BULGARIAN,
    category: CategoryQuery = None,
) -> list[ProductResponse]:
    records = await list_products(
        session,
        language=language,
        category=category,
    )

    return [
        build_product_response(product, translation) for product, translation in records
    ]


@router.get("/{slug}", response_model=ProductResponse)
async def get_product(
    slug: str,
    session: DatabaseSession,
    language: LanguageQuery = DocumentLanguage.BULGARIAN,
) -> ProductResponse:
    record = await get_product_by_slug(
        session,
        slug,
        language=language,
    )

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found.",
        )

    return build_product_response(*record)
