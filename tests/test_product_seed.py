import json

import pytest

from support_agent.db.product_seed import (
    DEFAULT_PRODUCT_CATALOG_PATH,
    InvalidProductCatalogError,
    build_product,
    load_product_catalog,
)
from support_agent.rag.schemas import DocumentLanguage


def test_product_catalog_contains_two_translations_for_every_product() -> None:
    products = load_product_catalog()

    assert len(products) == 10

    for product in products:
        assert {translation.language for translation in product.translations} == set(
            DocumentLanguage
        )


def test_build_product_converts_specs_to_json_objects() -> None:
    seed = load_product_catalog()[0]

    product = build_product(seed)

    assert product.slug == "luma-m4-mirrorless-camera"
    assert len(product.translations) == 2
    assert product.translations[0].specs[0] == {
        "label": "Sensor",
        "value": "24 MP APS-C CMOS",
    }


def test_product_catalog_rejects_duplicate_slugs(tmp_path) -> None:
    data = json.loads(DEFAULT_PRODUCT_CATALOG_PATH.read_text(encoding="utf-8"))
    data[1]["slug"] = data[0]["slug"]
    path = tmp_path / "products.json"
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(
        InvalidProductCatalogError,
        match="duplicate slug",
    ):
        load_product_catalog(path)
