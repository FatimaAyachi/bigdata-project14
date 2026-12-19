from pyspark.sql import SparkSession, functions as F

spark = (SparkSession.builder.appName("rebuild_sales")
         .config("spark.sql.shuffle.partitions", "16")
         .getOrCreate())

RAW = "hdfs://namenode:9000/ecommerce/raw"
OUT = "hdfs://namenode:9000/ecommerce/processed"

items = spark.read.csv(f"{RAW}/csv/big/order_items_big.csv", header=True, inferSchema=True)
products_c = spark.read.parquet(f"{OUT}/dim_products")
sellers_c = spark.read.parquet(f"{OUT}/dim_sellers")
customers_c = spark.read.parquet(f"{OUT}/dim_customers")
rate = spark.read.parquet(f"{OUT}/fx_rates").orderBy(F.col("date").desc()).first()["usd_brl"]
print(">>> Taux USD/BRL utilisé :", rate)

sales = (items
    .dropna(subset=["order_id", "product_id", "seller_id", "customer_id", "price"])
    .dropDuplicates(["order_id", "order_item_id"])
    .filter((F.col("price") > 0) & (F.col("freight_value") >= 0))
    .withColumn("total_value", F.round(F.col("price") + F.col("freight_value"), 2))
    .withColumn("price_usd", F.round(F.col("price") / F.lit(rate), 2))
    .withColumn("year", F.year("shipping_limit_date"))
    .withColumn("month", F.month("shipping_limit_date")))

sales = (sales.join(F.broadcast(products_c), "product_id", "left")
              .join(F.broadcast(sellers_c), "seller_id", "left")
              .join(F.broadcast(customers_c), "customer_id", "left"))

sales.write.mode("overwrite").partitionBy("year", "month").parquet(f"{OUT}/sales_items")

n = spark.read.parquet(f"{OUT}/sales_items").count()
print("=" * 40)
print("sales_items reconstruit :", n, "lignes")
print("=" * 40)
spark.stop()
