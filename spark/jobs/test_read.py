from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("test_read").getOrCreate()
base = "hdfs://namenode:9000/ecommerce/raw"

items = spark.read.csv(base + "/csv/big/order_items_big.csv",
                       header=True, inferSchema=True)
print("CSV big :", items.count(), "lignes")
items.printSchema()
items.show(3, truncate=False)

events = spark.read.json(base + "/json/")
print("JSON :", events.count(), "lignes")
events.printSchema()

spark.stop()