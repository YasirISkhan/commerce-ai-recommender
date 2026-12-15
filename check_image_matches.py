import csv
from pathlib import Path
from collections import Counter

csv_path = Path(r"F:\scrapper\data\products_final.csv")
image_dir = Path(r"F:\scrapper\data\images")

extensions = {".jpg", ".jpeg", ".png", ".webp"}

with open(csv_path, encoding="utf-8-sig", newline="") as f:
    products = list(csv.DictReader(f))

def normalize(value):
    value = str(value).strip()
    return value

image_files = [
    p for p in image_dir.iterdir()
    if p.is_file() and p.suffix.lower() in extensions
]

image_lookup = {}

for image in image_files:
    stem = image.stem.strip()

    image_lookup.setdefault(stem, []).append(image.name)

product_ids = [normalize(p["product_id"]) for p in products]

matched = [pid for pid in product_ids if pid in image_lookup]
missing = [p for p in products if normalize(p["product_id"]) not in image_lookup]

duplicate_ids = [
    pid for pid, count in Counter(product_ids).items() if count > 1
]

duplicate_images = {
    key: names for key, names in image_lookup.items()
    if len(names) > 1
}

print("\n========== IMAGE MATCHING REPORT ==========")
print("CSV products:", len(products))
print("Image files:", len(image_files))
print("Matched products:", len(matched))
print("Missing image matches:", len(missing))
print("Duplicate CSV product IDs:", duplicate_ids)
print("Duplicate normalized image names:", duplicate_images)

print("\n========== PRODUCTS WITHOUT MATCHING IMAGES ==========")

for p in missing:
    print(
        p["product_id"],
        "|", p["brand"],
        "|", p["model"],
        "|", p["name"]
    )

print("\n========== IMAGE FILES NOT MATCHED TO CSV ==========")

csv_id_set = set(product_ids)

for image_id, names in image_lookup.items():
    if image_id not in csv_id_set:
        print(image_id, "|", ", ".join(names))

