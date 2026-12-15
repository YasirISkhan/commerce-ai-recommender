
from app.config import VECTOR_BACKEND
from app.database import filter_product_ids


class ProductSearchEngine:

    def __init__(self):

        if VECTOR_BACKEND == "neon":
            from app.retrieval.neon_vector_store import NeonVectorStore

            self.vector_store = NeonVectorStore()

        else:
            from app.retrieval.vector_store import ProductVectorStore

            self.vector_store = ProductVectorStore()

    @staticmethod
    def _rank(products: list[dict]) -> list[dict]:

        ranked = []

        for product in products:
            distance = max(
                float(product.get("semantic_distance", 0.0)),
                0.0,
            )

            semantic_score = 1.0 / (1.0 + distance)

            product["recommendation_score"] = round(
                semantic_score,
                4,
            )

            ranked.append(product)

        return sorted(
            ranked,
            key=lambda item: item["recommendation_score"],
            reverse=True,
        )

    def search(
        self,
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
        query_embedding: list[float] | None = None,
    ) -> list[dict]:

        allowed_ids = filter_product_ids(
            brand=brand,
            model=model,
            currency=currency,
            min_price=min_price,
            max_price=max_price,
            min_ram_gb=min_ram_gb,
            max_ram_gb=max_ram_gb,
            min_storage_gb=min_storage_gb,
            max_storage_gb=max_storage_gb,
            network=network,
            availability=availability,
            processor=processor,
            color=color,
        )

        if VECTOR_BACKEND == "neon":

            if query_embedding is None:
                raise ValueError(
                    "A browser-generated query embedding is required "
                    "when VECTOR_BACKEND is set to neon."
                )

            results = self.vector_store.search(
                query_embedding=query_embedding,
                n_results=max(limit, 10),
                allowed_product_ids=allowed_ids,
            )

        else:
            results = self.vector_store.search(
                query=query,
                n_results=max(limit, 10),
                allowed_product_ids=allowed_ids,
            )

        return self._rank(results)[:limit]
