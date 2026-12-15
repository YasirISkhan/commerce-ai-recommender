
import pandas as pd

from app.database import get_all_products

CSV_PATH = r"F:\scrapper\data\products_final.csv"

# Read current dataset
df = pd.read_csv(CSV_PATH, dtype={"product_id": str})
csv_ids = set(df["product_id"].str.strip())

# Read database products
db_products = get_all_products()
db_ids = {str(product.product_id).strip() for product in db_products}

# Compare
extra_ids = db_ids - csv_ids
missing_ids = csv_ids - db_ids

print("CSV products:", len(csv_ids))
print("Database products:", len(db_ids))
print("Extra database products:", len(extra_ids))
print("Missing database products:", len(missing_ids))

print("\nEXTRA DATABASE PRODUCT IDs:")
for product_id in sorted(extra_ids):
    print(product_id)

print("\nMISSING DATABASE PRODUCT IDs:")
for product_id in sorted(missing_ids):
    print(product_id)
