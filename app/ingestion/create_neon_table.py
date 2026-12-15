
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

neon_url = os.getenv("NEON_DATABASE_URL")

if not neon_url:
    raise ValueError("NEON_DATABASE_URL is missing from .env")

print("Connecting to Neon...")

with psycopg.connect(neon_url) as connection:
    with connection.cursor() as cursor:
        cursor.execute(
            "CREATE EXTENSION IF NOT EXISTS vector;"
        )

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS product_embeddings (
                product_id TEXT PRIMARY KEY,
                embedding VECTOR(384) NOT NULL,
                embedding_model TEXT NOT NULL
                    DEFAULT 'all-MiniLM-L6-v2',
                updated_at TIMESTAMPTZ DEFAULT NOW()
            );
        """)

        cursor.execute("""
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_schema = 'public'
              AND table_name = 'product_embeddings';
        """)

        exists = cursor.fetchone()[0]

        if exists != 1:
            raise RuntimeError("Table creation could not be verified.")

print("Neon product_embeddings table created successfully.")
