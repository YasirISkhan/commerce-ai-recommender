
from pathlib import Path

import pandas as pd
from sqlalchemy import delete, select

from app.database import SessionLocal, ProductDB
from app.retrieval.vector_store import ProductVectorStore


CSV_PATH = Path(r"F:\scrapper\data\products_final.csv")


def main():
    print("Loading current product dataset...")

    df = pd.read_csv(
        CSV_PATH,
        dtype={"product_id": "string"},
    )

    csv_ids = set(df["product_id"].str.strip().dropna())

    if len(csv_ids) != len(df):
        raise ValueError(
            "CSV contains missing or duplicate product IDs. "
            "Cleanup cancelled."
        )

    print(f"Current CSV products: {len(csv_ids)}")

    # -----------------------------------------------
    # Read PostgreSQL product IDs
    # -----------------------------------------------

    with SessionLocal() as session:
        db_ids = set(
            session.scalars(
                select(ProductDB.product_id)
            ).all()
        )

    # -----------------------------------------------
    # Read ChromaDB product IDs
    # -----------------------------------------------

    vector_store = ProductVectorStore()

    chroma_result = vector_store.collection.get(
        include=[],
        limit=10000,
    )

    chroma_ids = set(chroma_result["ids"])

    print(f"PostgreSQL products: {len(db_ids)}")
    print(f"ChromaDB products: {len(chroma_ids)}")

    # -----------------------------------------------
    # Identify obsolete and missing products
    # -----------------------------------------------

    stale_db_ids = db_ids - csv_ids
    stale_chroma_ids = chroma_ids - csv_ids

    missing_db_ids = csv_ids - db_ids
    missing_chroma_ids = csv_ids - chroma_ids

    print("\nObsolete PostgreSQL records:", len(stale_db_ids))
    print("Obsolete ChromaDB records:", len(stale_chroma_ids))

    if missing_db_ids or missing_chroma_ids:
        print("\nCleanup cancelled: current products are missing.")

        print("Missing from PostgreSQL:", sorted(missing_db_ids))
        print("Missing from ChromaDB:", sorted(missing_chroma_ids))

        return

    if not stale_db_ids and not stale_chroma_ids:
        print("\nBoth stores are already synchronized.")
        return

    print("\nProducts scheduled for deletion:")

    for product_id in sorted(stale_db_ids | stale_chroma_ids):
        print(product_id)

    confirmation = input(
        "\nType DELETE to remove these obsolete records: "
    )

    if confirmation != "DELETE":
        print("Cleanup cancelled. No records deleted.")
        return

    # -----------------------------------------------
    # Delete obsolete ChromaDB records
    # -----------------------------------------------

    if stale_chroma_ids:
        vector_store.collection.delete(
            ids=sorted(stale_chroma_ids)
        )

        print("\nObsolete ChromaDB records deleted.")

    # -----------------------------------------------
    # Delete obsolete PostgreSQL records
    # -----------------------------------------------

    if stale_db_ids:
        with SessionLocal() as session:
            session.execute(
                delete(ProductDB).where(
                    ProductDB.product_id.in_(stale_db_ids)
                )
            )
            session.commit()

        print("Obsolete PostgreSQL records deleted.")

    # -----------------------------------------------
    # Final verification
    # -----------------------------------------------

    with SessionLocal() as session:
        final_db_count = len(
            session.scalars(
                select(ProductDB.product_id)
            ).all()
        )

    final_chroma_count = vector_store.collection.count()

    print("\n====================================")
    print("CATALOG SYNCHRONIZATION COMPLETED")
    print("PostgreSQL products:", final_db_count)
    print("ChromaDB products:", final_chroma_count)
    print("Expected products:", len(csv_ids))
    print("====================================")


if __name__ == "__main__":
    main()
