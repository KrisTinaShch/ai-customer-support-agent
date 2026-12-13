import json
from collections.abc import Sequence
from decimal import Decimal
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, TypeAdapter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import selectinload

from support_agent.db.session import async_session_factory
from support_agent.models.product import Product, ProductTranslation
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.product import ProductCategory, ProductSpec

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PRODUCT_CATALOG_PATH = PROJECT_ROOT / "catalog" / "products.json"


class ProductTranslationSeed(BaseModel):
    language: DocumentLanguage
    name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    badge: str = Field(min_length=1)
    condition: str = Field(min_length=1)
    condition_details: str = Field(min_length=1)
    included: str = Field(min_length=1)
    compatibility: str = Field(min_length=1)
    warranty: str = Field(min_length=1)
    specs: list[ProductSpec] = Field(min_length=1)


class ProductSeed(BaseModel):
    slug: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    brand: str = Field(min_length=1)
    category: ProductCategory
    price: Decimal = Field(ge=0)
    currency: str = Field(min_length=3, max_length=3)
    stock_quantity: int = Field(ge=0)
    image_key: str = Field(min_length=1)
    translations: list[ProductTranslationSeed] = Field(min_length=1)


class InvalidProductCatalogError(ValueError):
    """Raised when product seed data contains conflicting records."""


PRODUCT_SEED_ADAPTER = TypeAdapter(list[ProductSeed])


def load_product_catalog(
    path: Path = DEFAULT_PRODUCT_CATALOG_PATH,
) -> list[ProductSeed]:
    data = json.loads(path.read_text(encoding="utf-8"))
    products = PRODUCT_SEED_ADAPTER.validate_python(data)

    _validate_unique_values(products, "slug")
    _validate_unique_values(products, "sku")

    required_languages = set(DocumentLanguage)

    for product in products:
        languages = {translation.language for translation in product.translations}

        if languages != required_languages:
            raise InvalidProductCatalogError(
                f"Product {product.slug!r} must have English and Bulgarian translations."
            )

        if len(languages) != len(product.translations):
            raise InvalidProductCatalogError(
                f"Product {product.slug!r} contains duplicate translations."
            )

    return products


def build_product(seed: ProductSeed) -> Product:
    return Product(
        slug=seed.slug,
        sku=seed.sku,
        brand=seed.brand,
        category=seed.category,
        price=seed.price,
        currency=seed.currency,
        stock_quantity=seed.stock_quantity,
        image_key=seed.image_key,
        translations=[
            ProductTranslation(
                language=translation.language,
                name=translation.name,
                description=translation.description,
                badge=translation.badge,
                condition=translation.condition,
                condition_details=translation.condition_details,
                included=translation.included,
                compatibility=translation.compatibility,
                warranty=translation.warranty,
                specs=[spec.model_dump() for spec in translation.specs],
            )
            for translation in seed.translations
        ],
    )


async def seed_products(
    *,
    session_factory: async_sessionmaker[AsyncSession] = async_session_factory,
    path: Path = DEFAULT_PRODUCT_CATALOG_PATH,
) -> tuple[int, int]:
    product_seeds = load_product_catalog(path)

    async with session_factory() as session, session.begin():
        result = await session.scalars(
            select(Product).options(selectinload(Product.translations))
        )
        existing_products = {product.slug: product for product in result}

        added_count = 0
        updated_count = 0

        for seed in product_seeds:
            product = existing_products.get(seed.slug)

            if product is None:
                session.add(build_product(seed))
                added_count += 1
                continue

            _update_product(product, seed)
            updated_count += 1

    return added_count, updated_count


def _update_product(product: Product, seed: ProductSeed) -> None:
    product.sku = seed.sku
    product.brand = seed.brand
    product.category = seed.category
    product.price = seed.price
    product.currency = seed.currency
    product.stock_quantity = seed.stock_quantity
    product.image_key = seed.image_key

    translations_by_language = {
        translation.language: translation for translation in product.translations
    }

    for translation_seed in seed.translations:
        translation = translations_by_language.get(translation_seed.language)

        if translation is None:
            translation = ProductTranslation(
                language=translation_seed.language,
            )
            product.translations.append(translation)

        translation.name = translation_seed.name
        translation.description = translation_seed.description
        translation.badge = translation_seed.badge
        translation.condition = translation_seed.condition
        translation.condition_details = translation_seed.condition_details
        translation.included = translation_seed.included
        translation.compatibility = translation_seed.compatibility
        translation.warranty = translation_seed.warranty
        translation.specs = [spec.model_dump() for spec in translation_seed.specs]


def _validate_unique_values(
    products: Sequence[ProductSeed],
    field_name: Literal["slug", "sku"],
) -> None:
    values = [getattr(product, field_name) for product in products]

    if len(values) != len(set(values)):
        raise InvalidProductCatalogError(
            f"Product catalog contains duplicate {field_name} values."
        )
