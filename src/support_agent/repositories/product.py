from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from support_agent.models.product import Product, ProductTranslation
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.product import ProductCategory

ProductRecord = tuple[Product, ProductTranslation]


async def list_products(
    session: AsyncSession,
    *,
    language: DocumentLanguage,
    category: ProductCategory | None = None,
) -> list[ProductRecord]:
    statement = (
        select(Product, ProductTranslation)
        .join(Product.translations)
        .where(ProductTranslation.language == language)
        .order_by(Product.id)
    )

    if category is not None:
        statement = statement.where(Product.category == category)

    result = await session.execute(statement)

    return list(result.tuples())


async def get_product_by_slug(
    session: AsyncSession,
    slug: str,
    *,
    language: DocumentLanguage,
) -> ProductRecord | None:
    statement = (
        select(Product, ProductTranslation)
        .join(Product.translations)
        .where(
            Product.slug == slug,
            ProductTranslation.language == language,
        )
    )
    result = await session.execute(statement)

    return result.tuples().one_or_none()
