import csv
import random
import os
from datetime import datetime, timezone

# Configuration
N = 2_000_000
SEED = 42

BASE = "data/raw/csv/olist"
OUT_DIR = "data/raw/csv_big"
OUT_FILE = os.path.join(OUT_DIR, "order_items_big.csv")

ITEMS_FILE = os.path.join(BASE, "olist_order_items_dataset.csv")
ORDERS_FILE = os.path.join(BASE, "olist_orders_dataset.csv")


def load_csv(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    random.seed(SEED)
    os.makedirs(OUT_DIR, exist_ok=True)

    print("Loading Olist data...")

    items = load_csv(ITEMS_FILE)
    orders = load_csv(ORDERS_FILE)

    # Link each order to its real customer
    order_customers = {
        row["order_id"]: row["customer_id"]
        for row in orders
    }

    # Keep only order items with a valid customer
    valid_items = [
        row for row in items
        if row["order_id"] in order_customers
    ]

    if not valid_items:
        raise ValueError("No valid order items found.")

    print(f"Valid source records: {len(valid_items)}")
    print(f"Generating {N:,} synthetic records...")

    generated_at = datetime.now(timezone.utc).isoformat()

    columns = [
        "synthetic_record_id",
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "customer_id",
        "shipping_limit_date",
        "price",
        "freight_value",
        "record_source",
        "generation_timestamp"
    ]

    with open(OUT_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()

        for i in range(1, N + 1):
            source = random.choice(valid_items)

            writer.writerow({
                "synthetic_record_id": f"SYN-{i:07d}",
                "order_id": source["order_id"],
                "order_item_id": source["order_item_id"],
                "product_id": source["product_id"],
                "seller_id": source["seller_id"],
                "customer_id": order_customers[source["order_id"]],
                "shipping_limit_date": source["shipping_limit_date"],
                "price": source["price"],
                "freight_value": source["freight_value"],
                "record_source": "synthetic_sample",
                "generation_timestamp": generated_at
            })

            if i % 200_000 == 0:
                print(f"Generated: {i:,}/{N:,}")

    print("\nGeneration completed!")
    print(f"Output: {OUT_FILE}")
    print(f"Records: {N:,}")


if __name__ == "__main__":
    main()
