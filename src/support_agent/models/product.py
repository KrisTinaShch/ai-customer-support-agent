from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from support_agent.db.base import Base
from support_agent.rag.schemas import DocumentLanguage
from support_agent.schemas.product import ProductCategory


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)

    slug: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
    )

    sku: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
    )

    brand: Mapped[str] = mapped_column(String(100))

    category: Mapped[ProductCategory] = mapped_column(
        Enum(
            ProductCategory,
            name="product_category",
            values_callable=lambda enum_class: [
                category.value for category in enum_class
            ],
        ),
        index=True,
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        default="EUR",
    )

    stock_quantity: Mapped[int] = mapped_column(
        default=0,
    )

    image_key: Mapped[str] = mapped_column(String(100))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    translations: Mapped[list["ProductTranslation"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class ProductTranslation(Base):
    __tablename__ = "product_translations"
    __table_args__ = (
        UniqueConstraint(
            "product_id",
            "language",
            name="uq_product_translation_language",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    product_id: Mapped[int] = mapped_column(
        ForeignKey(
            "products.id",
            ondelete="CASCADE",
        ),
        index=True,
    )

    language: Mapped[DocumentLanguage] = mapped_column(
        Enum(
            DocumentLanguage,
            name="product_language",
            values_callable=lambda enum_class: [
                language.value for language in enum_class
            ],
        ),
    )

    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    badge: Mapped[str] = mapped_column(String(100))
    condition: Mapped[str] = mapped_column(String(100))
    condition_details: Mapped[str] = mapped_column(Text)
    included: Mapped[str] = mapped_column(Text)
    compatibility: Mapped[str] = mapped_column(Text)
    warranty: Mapped[str] = mapped_column(Text)

    specs: Mapped[list[dict[str, str]]] = mapped_column(
        JSONB,
        default=list,
    )

    product: Mapped[Product] = relationship(
        back_populates="translations",
    )
