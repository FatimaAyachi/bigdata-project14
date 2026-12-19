from pyspark.sql import SparkSession
spark = SparkSession.builder.appName("check").getOrCreate()
OUT = "hdfs://namenode:9000/ecommerce/processed"
for t in ["sales_items", "order_events", "dim_products", "dim_sellers", "dim_customers", "fx_rates"]:
    print(t, spark.read.parquet(f"{OUT}/{t}").count())
s = spark.read.parquet(f"{OUT}/sales_items")
print("Ventes sans catégorie :", s.filter("category = 'unknown'").count())
s.groupBy("category").count().orderBy("count", ascending=False).show(5)
spark.stop()