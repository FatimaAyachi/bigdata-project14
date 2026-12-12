import csv, json, random, uuid, os
from datetime import datetime, timedelta

N = 2_000_000          
PER_FILE = 500_000    
OUT = "data/raw/json"
os.makedirs(OUT, exist_ok=True)

def col(path, name):
    with open(path, newline="", encoding="utf-8") as f:
        return [r[name] for r in csv.DictReader(f)]

base = "data/raw/olist/"
customers = col(base + "olist_customers_dataset.csv", "customer_id")
products  = col(base + "olist_products_dataset.csv", "product_id")
sellers   = col(base + "olist_sellers_dataset.csv", "seller_id")

pay_types = ["credit_card", "boleto", "voucher", "debit_card"]
pay_w     = [74, 19, 6, 1]
statuses  = ["delivered", "shipped", "canceled", "processing"]
status_w  = [85, 8, 4, 3]
start = datetime(2023, 1, 1)

file_idx, f = 0, None
for i in range(N):
    if i % PER_FILE == 0:
        if f: f.close()
        file_idx += 1
        f = open(f"{OUT}/orders_{file_idx:03d}.json", "w", encoding="utf-8")
    rec = {
        "order_id": uuid.uuid4().hex,
        "customer_id": random.choice(customers),
        "product_id": random.choice(products),
        "seller_id": random.choice(sellers),
        "order_status": random.choices(statuses, status_w)[0],
        "order_timestamp": (start + timedelta(seconds=random.randint(0, 3*365*86400))).isoformat(),
        "payment_type": random.choices(pay_types, pay_w)[0],
        "payment_installments": random.randint(1, 12),
        "price": round(random.uniform(5, 800), 2),
        "freight_value": round(random.uniform(0, 80), 2),
    }
    f.write(json.dumps(rec) + "\n")
f.close()
print("Terminé:", N, "enregistrements")