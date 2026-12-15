
import math

import psycopg

from app.config import NEON_DATABASE_URL, EMBEDDING_DIMENSION


class NeonVectorStore:

    def __init__(self):
        if not NEON_DATABASE_URL:
            raise ValueError("NEON_DATABASE_URL is not configured.")

    @staticmethod
    def _validate_embedding(embedding):
        if not isinstance(embedding, list):
            raise ValueError("Query embedding must be a list.")

        if len(embedding) != EMBEDDING_DIMENSION:
            raise ValueError(
                f"Expected {EMBEDDING_DIMENSION} dimensions, "
                f"received {len(embedding)}."
            )

        vector = [float(value) for value in embedding]

        if not all(math.isfinite(value) for value in vector):
            raise ValueError("Embedding contains invalid values.")

        return vector

    def search(
        self,
        query_embedding: list[float],
        n_results: int = 10,
        allowed_product_ids: list[str] | None = None,
    ) -> list[dict]:

        if allowed_product_ids is not None and not allowed_product_ids:
            return []

        vector = self._validate_embedding(query_embedding)

        vector_text = "[" + ",".join(
            str(value) for value in vector
        ) + "]"

        limit = max(1, min(int(n_results), 50))

        sql = """
            SELECT
                product_id,
                embedding <=> %s::vector AS semantic_distance
            FROM product_embeddings
        """

        params = [vector_text]

        if allowed_product_ids is not None:
            sql += " WHERE product_id = ANY(%s)"
            params.append(allowed_product_ids)

        sql += """
            ORDER BY embedding <=> %s::vector
            LIMIT %s
        """

        params.extend([vector_text, limit])

        with psycopg.connect(NEON_DATABASE_URL) as connection:
            with connection.cursor() as cursor:
                cursor.execute(sql, params)
                rows = cursor.fetchall()

        return [
            {
                "product_id": str(row[0]),
                "semantic_distance": float(row[1]),
            }
            for row in rows
        ]
