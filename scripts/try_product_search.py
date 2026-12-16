import asyncio

from support_agent.db.session import async_session_factory
from support_agent.rag.schemas import DocumentLanguage
from support_agent.services.product_catalog import ProductCatalogService


async def main() -> None:
    service = ProductCatalogService(async_session_factory)

    products = await service.search(
        "статив",
        language=DocumentLanguage.BULGARIAN,
    )

    print(f"Found products: {len(products)}")

    for product in products:
        print()
        print(f"Name: {product.name}")
        print(f"Price: {product.price} {product.currency}")
        print(f"Stock: {product.stock_quantity}")
        print(f"SKU: {product.sku}")


if __name__ == "__main__":
    asyncio.run(main())
