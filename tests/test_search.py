from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.retrieval.product_search import ProductSearchEngine


def test_search_returns_products():
    engine = ProductSearchEngine()

    results = engine.search(
        query="wireless headphones with a microphone and noise cancellation",
        currency="USD",
        max_price=100,
        connectivity="Wireless",
        has_microphone=True,
        noise_cancellation=True,
        limit=5,
    )

    assert results
    assert all(product["price"] <= 100 for product in results)
    assert all(product["currency"] == "USD" for product in results)
    assert all(product["connectivity"].lower() == "wireless" for product in results)
    assert all(product["has_microphone"] is True for product in results)
    assert all(product["noise_cancellation"] is True for product in results)
