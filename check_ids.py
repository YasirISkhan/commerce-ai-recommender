import csv
from sqlalchemy import select
from app.database import SessionLocal, ProductDB

csv_path = r"F:\scrapper\data\products_final.csv"

with open(csv_path, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

affected = [
    row for row in rows
    if "E+" in row["product_id"].upper()
]

gtins = [row["gtin13"].strip() for row in affected]

with SessionLocal() as session:
    results = session.scalars(
        select(ProductDB).where(ProductDB.gtin13.in_(gtins))
    ).all()

    db_by_gtin = {}
    for product in results:
        db_by_gtin.setdefault(product.gtin13, []).append(product)

    print("\nCSV PRODUCT ID | GTIN13 | DATABASE PRODUCT ID | MATCH")
    print("-" * 100)

    for row in affected:
        gtin = row["gtin13"].strip()
        matches = db_by_gtin.get(gtin, [])

        if len(matches) == 1:
            p = matches[0]
            print(
                row["product_id"], "|", gtin, "|",
                p.product_id, "|",
                p.brand, p.model
            )
        elif len(matches) == 0:
            print(row["product_id"], "|", gtin, "| NOT FOUND")
        else:
            print(row["product_id"], "|", gtin, "| MULTIPLE MATCHES")

