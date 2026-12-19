from sqlalchemy import or_, select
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


async def search_products(
    session: AsyncSession,
    query: str,
    *,
    language: DocumentLanguage,
    limit: int = 5,
) -> list[ProductRecord]:
    normalized_query = query.strip()

    if not normalized_query:
        return []

    search_pattern = f"%{normalized_query}%"

    translation_match = Product.translations.any(
        or_(
            ProductTranslation.name.ilike(search_pattern),
            ProductTranslation.description.ilike(search_pattern),
        )
    )

    statement = (
        select(Product, ProductTranslation)
        .join(Product.translations)
        .where(
            ProductTranslation.language == language,
            or_(
                translation_match,
                Product.slug.ilike(search_pattern),
                Product.sku.ilike(search_pattern),
                Product.brand.ilike(search_pattern),
            ),
        )
        .order_by(Product.id)
        .limit(limit)
    )

    result = await session.execute(statement)

    return list(result.tuples())
