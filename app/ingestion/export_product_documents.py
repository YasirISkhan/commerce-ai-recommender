
import json
from pathlib import Path

import pandas as pd


CSV_PATH = Path(r"F:\scrapper\data\products_final.csv")

OUTPUT_PATH = (
    Path(__file__).resolve().parents[2]
    / "frontend"
    / "react-app"
    / "public"
    / "product_documents.json"
)


def product_document(product):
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


def main():
    print("Reading product CSV...")

    df = pd.read_csv(CSV_PATH)

    documents = []

    for _, row in df.iterrows():
        product = row.to_dict()

        documents.append({
            "product_id": str(product["product_id"]),
            "document": product_document(product),
        })

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            documents,
            file,
            ensure_ascii=False,
            indent=2
        )

    print("Product document export successful.")
    print(f"Products exported: {len(documents)}")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
