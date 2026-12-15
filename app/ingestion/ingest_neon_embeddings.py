
import os
import json
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer


# --------------------------------------------------
# Configuration
# --------------------------------------------------

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]

CSV_PATH = Path(r"F:\scrapper\data\products_final.csv")

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EXPECTED_DIMENSIONS = 384
BATCH_SIZE = 16

DATABASE_URL = os.getenv("NEON_DATABASE_URL")

if not DATABASE_URL:
    raise ValueError(
        "NEON_DATABASE_URL is missing from your .env file."
    )


# --------------------------------------------------
# Product document construction
# Keep identical to the existing ChromaDB format.
# --------------------------------------------------

def product_document(product):
    description = product.get("description") or "Not specified"
    network = product.get("network") or "Not specified"
    processor = product.get("processor") or "Not specified"
    color = product.get("color") or "Not specified"

    ram = product.get("ram_gb")
    storage = product.get("storage_gb")

    ram_text = (
        f"{ram} GB RAM"
        if pd.notna(ram)
        else "RAM not specified"
    )

    storage_text = (
        f"{storage} GB storage"
        if pd.notna(storage)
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


# --------------------------------------------------
# Main ingestion
# --------------------------------------------------

def main():

    print("Loading product dataset...")

    df = pd.read_csv(CSV_PATH)

    required_columns = [
        "product_id", "brand", "model", "name",
        "description", "price", "currency",
        "availability", "ram_gb", "storage_gb",
        "network", "processor", "color"
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing CSV columns: {missing}")

    df = df.where(pd.notna(df), None)

    products = df.to_dict(orient="records")

    print(f"Loaded {len(products)} products.")

    print("Creating product documents...")

    documents = [
        product_document(product)
        for product in products
    ]

    print("Loading SentenceTransformer model...")

    model = SentenceTransformer(MODEL_NAME)

    print("Generating product embeddings...")

    embeddings = model.encode(
        documents,
        batch_size=BATCH_SIZE,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=True,
    )

    if embeddings.shape != (
        len(products),
        EXPECTED_DIMENSIONS
    ):
        raise ValueError(
            f"Unexpected embedding shape: {embeddings.shape}"
        )

    print("Connecting to Neon PostgreSQL...")

    with psycopg.connect(DATABASE_URL) as connection:

        with connection.cursor() as cursor:

            records = []

            for product, embedding in zip(products, embeddings):

                vector = json.dumps(
                    embedding.astype(float).tolist()
                )

                records.append((
                    str(product["product_id"]),
                    vector,
                    MODEL_NAME
                ))

            cursor.executemany(
                """
                INSERT INTO product_embeddings
                    (product_id, embedding, embedding_model)
                VALUES
                    (%s, %s::vector, %s)
                ON CONFLICT (product_id)
                DO UPDATE SET
                    embedding = EXCLUDED.embedding,
                    embedding_model = EXCLUDED.embedding_model,
                    updated_at = NOW()
                """,
                records,
            )

    print("\nEmbedding ingestion completed successfully.")
    print(f"Products processed: {len(products)}")
    print(f"Embedding dimensions: {EXPECTED_DIMENSIONS}")


if __name__ == "__main__":
    main()
