
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv


# --------------------------------------------------
# Paths and configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = Path(r"F:\scrapper\data\products_final.csv")
IMAGE_DIR = Path(r"F:\scrapper\data\images")

load_dotenv(PROJECT_ROOT / ".env")

NEON_DATABASE_URL = os.getenv("NEON_DATABASE_URL")

if not NEON_DATABASE_URL:
    raise ValueError("NEON_DATABASE_URL is missing from .env")

# Direct the database module to Neon for this script only.
# This does not change your .env or local application settings.
os.environ["DATABASE_URL"] = NEON_DATABASE_URL


# Import only after setting DATABASE_URL.
from app.database import (
    init_db,
    upsert_products,
    SessionLocal,
    ProductDB,
)


REQUIRED_COLUMNS = [
    "product_id",
    "brand",
    "model",
    "name",
    "description",
    "gtin13",
    "mpn",
    "price",
    "currency",
    "availability",
    "ram_gb",
    "storage_gb",
    "network",
    "processor",
    "color",
]


SUPPORTED_IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
}


def build_image_lookup():
    if not IMAGE_DIR.exists():
        raise FileNotFoundError(
            f"Image directory not found: {IMAGE_DIR}"
        )

    lookup = {}

    for path in IMAGE_DIR.iterdir():
        if path.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS:
            lookup[path.stem] = path.name

    return lookup


def main():
    print("Reading smartphone dataset...")

    if not CSV_PATH.exists():
        raise FileNotFoundError(CSV_PATH)

    df = pd.read_csv(
        CSV_PATH,
        dtype={
            "product_id": "string",
            "gtin13": "string",
            "mpn": "string",
        },
    )

    missing = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing CSV columns: {sorted(missing)}"
        )

    df = df[REQUIRED_COLUMNS].copy()

    if df["product_id"].isna().any():
        raise ValueError("Some products have missing product IDs.")

    if df["product_id"].duplicated().any():
        raise ValueError("Duplicate product IDs found.")

    image_lookup = build_image_lookup()

    products = []

    for item in df.to_dict(orient="records"):
        product_id = str(item["product_id"]).strip()

        item["product_id"] = product_id
        item["image_filename"] = image_lookup.get(product_id)

        products.append(item)

    print(f"Products validated: {len(products)}")
    print(
        "Products with matching images:",
        sum(bool(p["image_filename"]) for p in products),
    )

    print("\nCreating Neon database tables...")

    init_db()

    print("Tables created successfully.")

    print("\nUploading product records to Neon...")

    upsert_products(products)

    with SessionLocal() as session:
        product_count = session.query(ProductDB).count()

        image_count = (
            session.query(ProductDB)
            .filter(ProductDB.image_filename.isnot(None))
            .count()
        )

    print("\n" + "=" * 45)
    print("NEON PRODUCT UPLOAD COMPLETE")
    print("=" * 45)
    print(f"Products in Neon: {product_count}")
    print(f"Products with images: {image_count}")
    print("Product table: products")
    print("Usage table: agent_daily_usage")
    print("=" * 45)

    if product_count != len(products):
        raise RuntimeError(
            "Neon product count does not match the CSV."
        )


if __name__ == "__main__":
    main()
