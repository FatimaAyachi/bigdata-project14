import csv, random, uuid, os
from datetime import datetime, timedelta

N = 2_000_000
OUT = "data/raw/csv_big"
os.makedirs(OUT, exist_ok=True)

def col(path, name):
    with open(path, newline="", encoding="utf-8") as f:
        return [r[name] for r in csv.DictReader(f)]

base = "data/raw/olist/"
customers = col(base + "olist_customers_dataset.csv", "customer_id")
products  = col(base + "olist_products_dataset.csv", "product_id")
sellers   = col(base + "olist_sellers_dataset.csv", "seller_id")
start = datetime(2023, 1, 1)

with open(f"{OUT}/order_items_big.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["order_id","order_item_id","product_id","seller_id",
                "customer_id","shipping_limit_date","price","freight_value"])
    for i in range(N):
        w.writerow([
            uuid.uuid4().hex,
            random.randint(1, 5),
            random.choice(products),
            random.choice(sellers),
            random.choice(customers),
            (start + timedelta(seconds=random.randint(0, 3*365*86400))).strftime("%Y-%m-%d %H:%M:%S"),
            round(random.uniform(5, 800), 2),
            round(random.uniform(0, 80), 2),
        ])
print("Terminé")