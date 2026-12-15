import chromadb

from app.config import CHROMA_PATH, EMBEDDING_MODEL
from app.retrieval.embeddings import ProductEmbedder


# Keep the old "products" collection untouched.
# Mobile phones use a separate collection.
COLLECTION_NAME = "mobile_phones"


class ProductVectorStore:

    def __init__(self, reset_collection: bool = False):
        self.client = chromadb.PersistentClient(path=CHROMA_PATH)

        if reset_collection:
            try:
                self.client.delete_collection(name=COLLECTION_NAME)
                print("Mobile phone Chroma collection deleted.")
            except Exception:
                pass

        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={
                "description": "Mobile phone product catalog",
            },
        )

        self.embedder = ProductEmbedder(EMBEDDING_MODEL)

    @staticmethod
    def product_document(product: dict) -> str:
        """
        Convert a mobile phone product into a text document
        suitable for semantic embedding.
        """

        description = product.get("description") or "Not specified"
        network = product.get("network") or "Not specified"
        processor = product.get("processor") or "Not specified"
        color = product.get("color") or "Not specified"

        ram = product.get("ram_gb")
        storage = product.get("storage_gb")

        ram_text = (
            f"{ram} GB RAM"
            if ram is not None
            else "RAM not specified"
        )

        storage_text = (
            f"{storage} GB storage"
            if storage is not None
            else "Storage not specified"
        )

        return (
            f"Product: {product['name']}\n"
            f"Brand: {product['brand']}\n"
            f"Model: {product['model']}\n"
            f"Price: {product['price']} {product['currency']}\n"
            f"Availability: {product['availability']}\n"
            f"RAM: {ram_text}\n"
            f"Storage: {storage_text}\n"
            f"Network: {network}\n"
            f"Processor: {processor}\n"
            f"Color: {color}\n"
            f"Description: {description}\n"
        )

    @staticmethod
    def _metadata_value(value):
        """
        Chroma metadata cannot contain None.
        Convert missing values into a safe string.
        """
        if value is None:
            return "Not specified"

        return str(value)

    def add_products(self, products: list[dict]) -> None:

        if not products:
            print("No products to index.")
            return

        ids = []
        documents = []
        metadatas = []

        for product in products:

            product_id = str(product["product_id"])

            ids.append(product_id)

            # Create semantic document
            document = self.product_document(product)
            documents.append(document)

            # Create Chroma metadata
            metadata = {
                "product_id": product_id,
                "brand": str(product["brand"]),
                "model": str(product["model"]),
                "name": str(product["name"]),
                "price": float(product["price"]),
                "currency": str(product["currency"]),
                "availability": str(product["availability"]),
                "network": self._metadata_value(
                    product.get("network")
                ),
                "processor": self._metadata_value(
                    product.get("processor")
                ),
                "color": self._metadata_value(
                    product.get("color")
                ),
            }

            # Only add numeric metadata when available.
            if product.get("ram_gb") is not None:
                metadata["ram_gb"] = float(product["ram_gb"])

            if product.get("storage_gb") is not None:
                metadata["storage_gb"] = float(
                    product["storage_gb"]
                )

            if product.get("image_filename") is not None:
                metadata["image_filename"] = str(
                    product["image_filename"]
                )

            metadatas.append(metadata)

        # Generate embeddings.
        embeddings = self.embedder.embed_documents(documents)

        # Safety check.
        assert (
            len(ids)
            == len(documents)
            == len(metadatas)
            == len(embeddings)
        ), (
            f"Unequal lengths: "
            f"IDs={len(ids)}, "
            f"documents={len(documents)}, "
            f"metadata={len(metadatas)}, "
            f"embeddings={len(embeddings)}"
        )

        # Upsert into the mobile_phones collection.
        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

        print(
            f"Successfully indexed "
            f"{len(products)} products in ChromaDB."
        )

    def search(
        self,
        query: str,
        n_results: int = 10,
        allowed_product_ids: list[str] | None = None,
    ) -> list[dict]:

        # No products satisfy the structured filters.
        if allowed_product_ids is not None and not allowed_product_ids:
            return []

        total = self.collection.count()

        if total == 0:
            return []

        query_embedding = self.embedder.embed_query(query)

        requested = max(1, n_results)

        if allowed_product_ids is not None:
            requested = min(
                requested,
                len(allowed_product_ids),
            )

        requested = min(requested, total)

        kwargs = {
            "query_embeddings": [query_embedding],
            "n_results": requested,
        }

        # Apply PostgreSQL-selected product IDs as a Chroma filter.
        if allowed_product_ids is not None:
            kwargs["where"] = {
                "product_id": {
                    "$in": allowed_product_ids
                }
            }

        result = self.collection.query(**kwargs)

        if (
            not result.get("metadatas")
            or not result["metadatas"][0]
        ):
            return []

        products = []

        metadatas = result["metadatas"][0]
        distances = result.get("distances", [[]])[0]

        for index, metadata in enumerate(metadatas):

            item = dict(metadata)

            item["semantic_distance"] = (
                float(distances[index])
                if index < len(distances)
                else 0.0
            )

            products.append(item)

        return products