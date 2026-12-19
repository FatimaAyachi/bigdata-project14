from pyspark.sql import SparkSession, functions as F

spark = (SparkSession.builder.appName("clean_transform")
         .config("spark.sql.shuffle.partitions", "16")
         .getOrCreate())

RAW = "hdfs://namenode:9000/ecommerce/raw"
OUT = "hdfs://namenode:9000/ecommerce/processed"

# ---------- 1. LECTURE ----------
items = spark.read.csv(f"{RAW}/csv/big/order_items_big.csv", header=True, inferSchema=True)
events = spark.read.json(f"{RAW}/json/")
customers = spark.read.csv(f"{RAW}/csv/olist/olist_customers_dataset.csv", header=True)
products = spark.read.csv(f"{RAW}/csv/olist/olist_products_dataset.csv", header=True)
sellers = spark.read.csv(f"{RAW}/csv/olist/olist_sellers_dataset.csv", header=True)
trans = (spark.read.csv(f"{RAW}/csv/olist/product_category_name_translation.csv", header=True)
         .toDF("product_category_name", "product_category_name_english"))
fx = spark.read.json(f"{RAW}/api/")

raw_items, raw_events = items.count(), events.count()

# ---------- 2. TAUX DE CHANGE (API) ----------
fx_c = (fx.select("date", F.col("rates.BRL").alias("usd_brl"))
          .dropna().dropDuplicates(["date"]))
rate = fx_c.orderBy(F.col("date").desc()).first()["usd_brl"]
print(">>> Taux USD/BRL utilisé :", rate)

# ---------- 3. TABLES DE REFERENCE ----------
customers_c = (customers.dropna(subset=["customer_id"]).dropDuplicates(["customer_id"])
    .select("customer_id",
            F.initcap(F.trim("customer_city")).alias("customer_city"),
            F.upper(F.trim("customer_state")).alias("customer_state")))

sellers_c = (sellers.dropna(subset=["seller_id"]).dropDuplicates(["seller_id"])
    .select("seller_id",
            F.initcap(F.trim("seller_city")).alias("seller_city"),
            F.upper(F.trim("seller_state")).alias("seller_state")))

products_c = (products.dropna(subset=["product_id"]).dropDuplicates(["product_id"])
    .join(trans, "product_category_name", "left")
    .select("product_id",
            F.coalesce("product_category_name_english",
                       "product_category_name", F.lit("unknown")).alias("category"),
            F.col("product_weight_g").cast("int").alias("weight_g")))

def enrich(df):
    return (df.join(F.broadcast(products_c), "product_id", "left")
              .join(F.broadcast(sellers_c), "seller_id", "left")
              .join(F.broadcast(customers_c), "customer_id", "left"))

# ---------- 4. NETTOYAGE DES VENTES (CSV) ----------
sales = (items
    .dropna(subset=["order_id", "product_id", "seller_id", "customer_id", "price"])
    .dropDuplicates(["order_id", "order_item_id"])
    .filter((F.col("price") > 0) & (F.col("freight_value") >= 0))
    .withColumn("total_value", F.round(F.col("price") + F.col("freight_value"), 2))
    .withColumn("price_usd", F.round(F.col("price") / F.lit(rate), 2))
    .withColumn("year", F.year("shipping_limit_date"))
    .withColumn("month", F.month("shipping_limit_date")))
sales = enrich(sales)

# ---------- 5. NETTOYAGE DES EVENEMENTS (JSON) ----------
valid_pay = ["credit_card", "boleto", "voucher", "debit_card"]
ev = (events
    .dropna(subset=["order_id", "customer_id", "product_id", "order_status"])
    .dropDuplicates(["order_id"])
    .withColumn("order_status", F.lower(F.trim("order_status")))
    .withColumn("order_ts", F.to_timestamp("order_timestamp"))
    .filter(F.col("order_ts").isNotNull())
    .filter(F.col("payment_type").isin(valid_pay))
    .filter(F.col("payment_installments").between(1, 24))
    .filter((F.col("price") > 0) & (F.col("freight_value") >= 0))
    .withColumn("total_value", F.round(F.col("price") + F.col("freight_value"), 2))
    .withColumn("price_usd", F.round(F.col("price") / F.lit(rate), 2))
    .withColumn("year", F.year("order_ts"))
    .withColumn("month", F.month("order_ts"))
    .drop("order_timestamp"))
ev = enrich(ev)

# ---------- 6. ECRITURE EN PARQUET ----------
sales.write.mode("overwrite").partitionBy("year", "month").parquet(f"{OUT}/sales_items")
ev.write.mode("overwrite").partitionBy("year", "month").parquet(f"{OUT}/order_events")
products_c.write.mode("overwrite").parquet(f"{OUT}/dim_products")
sellers_c.write.mode("overwrite").parquet(f"{OUT}/dim_sellers")
customers_c.write.mode("overwrite").parquet(f"{OUT}/dim_customers")
fx_c.coalesce(1).write.mode("overwrite").parquet(f"{OUT}/fx_rates")

# ---------- 7. RAPPORT DE QUALITE ----------
clean_items = spark.read.parquet(f"{OUT}/sales_items").count()
clean_events = spark.read.parquet(f"{OUT}/order_events").count()
print("=" * 50)
print(f"VENTES   : brut {raw_items:>9} | propre {clean_items:>9} | rejeté {raw_items - clean_items}")
print(f"EVENTS   : brut {raw_events:>9} | propre {clean_events:>9} | rejeté {raw_events - clean_events}")
print("=" * 50)
spark.read.parquet(f"{OUT}/sales_items").select(
    "order_id", "category", "seller_state", "customer_state",
    "price", "price_usd", "year", "month").show(5, truncate=False)

spark.stop()