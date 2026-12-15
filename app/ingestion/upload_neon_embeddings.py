
import json
import math
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
INPUT_FILE = PROJECT_ROOT / "product_embeddings.json"

MODEL_NAME = "Xenova/all-MiniLM-L6-v2"
EXPECTED_DIMENSIONS = 384


def main():
    load_dotenv(PROJECT_ROOT / ".env")

    neon_url = os.getenv("NEON_DATABASE_URL")

    if not neon_url:
        raise ValueError(
            "NEON_DATABASE_URL is missing from your .env file."
        )

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Embedding file not found: {INPUT_FILE}"
        )

    print("Reading generated embeddings...")

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        embeddings = json.load(file)

    if not embeddings:
        raise ValueError("The embedding file is empty.")

    product_ids = set()

    for item in embeddings:
        product_id = str(item["product_id"])
        vector = item["embedding"]

        if product_id in product_ids:
            raise ValueError(f"Duplicate product ID: {product_id}")

        product_ids.add(product_id)

        if len(vector) != EXPECTED_DIMENSIONS:
            raise ValueError(
                f"Invalid dimensions for product {product_id}: "
                f"{len(vector)}"
            )

        if not all(
            isinstance(value, (int, float)) and math.isfinite(value)
            for value in vector
        ):
            raise ValueError(
                f"Invalid numerical values for product {product_id}"
            )

    print(f"Validated {len(embeddings)} product embeddings.")
    print("Connecting to Neon...")

    with psycopg.connect(neon_url) as connection:
        with connection.cursor() as cursor:

            query = """
                INSERT INTO product_embeddings (
                    product_id,
                    embedding,
                    embedding_model,
                    updated_at
                )
                VALUES (%s, %s::vector, %s, NOW())
                ON CONFLICT (product_id)
                DO UPDATE SET
                    embedding = EXCLUDED.embedding,
                    embedding_model = EXCLUDED.embedding_model,
                    updated_at = NOW();
            """

            records = [
                (
                    str(item["product_id"]),
                    json.dumps(item["embedding"]),
                    MODEL_NAME,
                )
                for item in embeddings
            ]

            print("Uploading embeddings...")

            cursor.executemany(query, records)

            cursor.execute("""
                SELECT
                    COUNT(*),
                    MIN(vector_dims(embedding)),
                    MAX(vector_dims(embedding))
                FROM product_embeddings;
            """)

            count, min_dimensions, max_dimensions = cursor.fetchone()

    print("\nUpload successful!")
    print(f"Total records in Neon: {count}")
    print(f"Minimum vector dimensions: {min_dimensions}")
    print(f"Maximum vector dimensions: {max_dimensions}")


if __name__ == "__main__":
    main()
