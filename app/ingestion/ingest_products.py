from pathlib import Path

import pandas as pd

from app.database import upsert_products
from app.retrieval.vector_store import ProductVectorStore


# --------------------------------------------------
# Dataset and image paths
# --------------------------------------------------

CSV_PATH = Path(r"F:\scrapper\data\products_final.csv")
IMAGE_DIR = Path(r"F:\scrapper\data\images")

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


# --------------------------------------------------
# Image matching
# --------------------------------------------------

def build_image_lookup() -> dict[str, str]:
    if not IMAGE_DIR.exists():
        raise FileNotFoundError(
            f"Image directory not found: {IMAGE_DIR}"
        )

    image_lookup = {}

    for image_path in IMAGE_DIR.iterdir():
        if image_path.suffix.lower() not in SUPPORTED_IMAGE_EXTENSIONS:
            continue

        product_id = image_path.stem

        if product_id in image_lookup:
            raise ValueError(
                f"Multiple images found for product ID: {product_id}"
            )

        image_lookup[product_id] = image_path.name

    return image_lookup


# --------------------------------------------------
# Load and validate dataset
# --------------------------------------------------

def load_products() -> list[dict]:

    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {CSV_PATH}"
        )

    df = pd.read_csv(
        CSV_PATH,
        dtype={
            "product_id": "string",
            "gtin13": "string",
            "mpn": "string",
        },
    )

    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required CSV columns: {sorted(missing_columns)}"
        )

    df = df[REQUIRED_COLUMNS].copy()

    # Validate product IDs.
    df["product_id"] = df["product_id"].str.strip()

    if df["product_id"].isna().any():
        raise ValueError("Dataset contains missing product IDs.")

    if df["product_id"].duplicated().any():
        raise ValueError("Dataset contains duplicate product IDs.")

    # Validate prices.
    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce",
    )

    if df["price"].isna().any() or (df["price"] <= 0).any():
        raise ValueError("Dataset contains invalid product prices.")

    # Match local images.
    image_lookup = build_image_lookup()

    df["image_filename"] = df["product_id"].map(image_lookup)

    missing_images = df.loc[
        df["image_filename"].isna(),
        "product_id",
    ].tolist()

    if missing_images:
        raise ValueError(
            f"Images missing for {len(missing_images)} products. "
            f"Example IDs: {missing_images[:10]}"
        )

    # Convert pandas missing values into Python None.
    df = df.astype(object).where(pd.notna(df), None)

    return df.to_dict(orient="records")


# --------------------------------------------------
# Import products into PostgreSQL
# --------------------------------------------------

def import_to_postgresql(products: list[dict]) -> None:

    print("\nImporting products into PostgreSQL...")

    upsert_products(products)

    print("PostgreSQL import completed.")


# --------------------------------------------------
# Index products in ChromaDB
# --------------------------------------------------

def index_in_chromadb(products: list[dict]) -> None:

    print("\nInitializing mobile phone vector store...")

    vector_store = ProductVectorStore()

    print("Generating embeddings and indexing products...")

    vector_store.add_products(products)

    print(
        f"ChromaDB mobile_phones collection count: "
        f"{vector_store.collection.count()}"
    )


# --------------------------------------------------
# Main ingestion pipeline
# --------------------------------------------------

def main():

    print("Loading mobile phone dataset...")

    products = load_products()

    print(f"Products loaded: {len(products)}")
    print("Local images matched successfully.")

    # Step 1: PostgreSQL
    import_to_postgresql(products)

    # Step 2: ChromaDB
    index_in_chromadb(products)

    print("\n====================================")
    print("PRODUCT INGESTION COMPLETED")
    print(f"Total products processed: {len(products)}")
    print("PostgreSQL: Updated")
    print("ChromaDB: Updated")
    print("Local images: Matched")
    print("====================================")


if __name__ == "__main__":
    main()