
import json

from langchain_core.tools import tool

from app.database import get_product
from app.retrieval.product_search import ProductSearchEngine


search_engine = ProductSearchEngine()


def _serialize_product(item: dict) -> dict:
    """Return complete product data with its semantic score."""

    product_id = str(item["product_id"])
    product = get_product(product_id)

    if product is None:
        return item

    return {
        "product_id": product.product_id,
        "brand": product.brand,
        "model": product.model,
        "name": product.name,
        "description": product.description,
        "gtin13": product.gtin13,
        "mpn": product.mpn,
        "price": float(product.price),
        "currency": product.currency,
        "availability": product.availability,
        "ram_gb": product.ram_gb,
        "storage_gb": product.storage_gb,
        "network": product.network,
        "processor": product.processor,
        "color": product.color,
        "image_filename": product.image_filename,
        "recommendation_score": item.get("recommendation_score"),
    }


def execute_product_search(
    arguments: dict,
    query_embedding: list[float] | None = None,
) -> str:
    """Execute product retrieval with an optional browser embedding."""

    results = search_engine.search(
        query=arguments.get("query", ""),
        brand=arguments.get("brand"),
        model=arguments.get("model"),
        currency=arguments.get("currency"),
        min_price=arguments.get("min_price"),
        max_price=arguments.get("max_price"),
        min_ram_gb=arguments.get("min_ram_gb"),
        max_ram_gb=arguments.get("max_ram_gb"),
        min_storage_gb=arguments.get("min_storage_gb"),
        max_storage_gb=arguments.get("max_storage_gb"),
        network=arguments.get("network"),
        availability=arguments.get("availability"),
        processor=arguments.get("processor"),
        color=arguments.get("color"),
        limit=max(1, min(int(arguments.get("limit", 5)), 10)),
        query_embedding=query_embedding,
    )

    products = [
        _serialize_product(item)
        for item in results
    ]

    return json.dumps(
        {"products": products},
        ensure_ascii=False,
        default=str,
    )


@tool
def search_products(
    query: str,
    brand: str | None = None,
    model: str | None = None,
    currency: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    min_ram_gb: float | None = None,
    max_ram_gb: float | None = None,
    min_storage_gb: float | None = None,
    max_storage_gb: float | None = None,
    network: str | None = None,
    availability: str | None = None,
    processor: str | None = None,
    color: str | None = None,
    limit: int = 5,
) -> str:
    """Search the mobile phone catalogue using natural language
    and optional structured product filters.
    """

    return execute_product_search({
        "query": query,
        "brand": brand,
        "model": model,
        "currency": currency,
        "min_price": min_price,
        "max_price": max_price,
        "min_ram_gb": min_ram_gb,
        "max_ram_gb": max_ram_gb,
        "min_storage_gb": min_storage_gb,
        "max_storage_gb": max_storage_gb,
        "network": network,
        "availability": availability,
        "processor": processor,
        "color": color,
        "limit": limit,
    })


@tool
def get_product_details(product_id: str) -> str:
    """Retrieve complete details for a product by product ID."""

    product = get_product(product_id)

    if product is None:
        return json.dumps({
            "error": f"Product {product_id} was not found."
        })

    return json.dumps(
        {
            "product": {
                "product_id": product.product_id,
                "brand": product.brand,
                "model": product.model,
                "name": product.name,
                "description": product.description,
                "gtin13": product.gtin13,
                "mpn": product.mpn,
                "price": float(product.price),
                "currency": product.currency,
                "availability": product.availability,
                "ram_gb": product.ram_gb,
                "storage_gb": product.storage_gb,
                "network": product.network,
                "processor": product.processor,
                "color": product.color,
                "image_filename": product.image_filename,
            }
        },
        ensure_ascii=False,
        default=str,
    )
