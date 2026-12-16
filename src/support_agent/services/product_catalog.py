from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from support_agent.models.product import Product, ProductTranslation
from support_agent.rag.schemas import DocumentLanguage
from support_agent.repositories.product import search_products
from support_agent.schemas.product import ProductResponse


def build_product_response(
    product: Product,
    translation: ProductTranslation,
) -> ProductResponse:
    return ProductResponse(
        slug=product.slug,
        sku=product.sku,
        brand=product.brand,
        category=product.category,
        language=translation.language,
        name=translation.name,
        description=translation.description,
        price=product.price,
        currency=product.currency,
        stock_quantity=product.stock_quantity,
        image_key=product.image_key,
        badge=translation.badge,
        condition=translation.condition,
        condition_details=translation.condition_details,
        included=translation.included,
        compatibility=translation.compatibility,
        warranty=translation.warranty,
        specs=translation.specs,
    )


class ProductCatalogService:
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
    ) -> None:
        self.session_factory = session_factory

    async def search(
        self,
        query: str,
        *,
        language: DocumentLanguage,
        limit: int = 5,
    ) -> list[ProductResponse]:
        async with self.session_factory() as session:
            records = await search_products(
                session,
                query,
                language=language,
                limit=limit,
            )

        return [
            build_product_response(product, translation)
            for product, translation in records
        ]
