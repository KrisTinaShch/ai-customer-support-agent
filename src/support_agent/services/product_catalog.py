from support_agent.models.product import Product, ProductTranslation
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
