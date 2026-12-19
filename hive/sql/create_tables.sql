CREATE DATABASE IF NOT EXISTS ecommerce;
USE ecommerce;

CREATE EXTERNAL TABLE IF NOT EXISTS sales_items (
  order_id STRING, order_item_id INT, product_id STRING, seller_id STRING,
  customer_id STRING, shipping_limit_date TIMESTAMP, price DOUBLE,
  freight_value DOUBLE, total_value DOUBLE, price_usd DOUBLE,
  category STRING, weight_g INT, seller_city STRING, seller_state STRING,
  customer_city STRING, customer_state STRING)
PARTITIONED BY (year INT, month INT)
STORED AS PARQUET
LOCATION 'hdfs://namenode:9000/ecommerce/processed/sales_items';

CREATE EXTERNAL TABLE IF NOT EXISTS order_events (
  customer_id STRING, freight_value DOUBLE, order_id STRING, order_status STRING,
  payment_installments BIGINT, payment_type STRING, price DOUBLE,
  product_id STRING, seller_id STRING, order_ts TIMESTAMP, total_value DOUBLE,
  price_usd DOUBLE, category STRING, weight_g INT, seller_city STRING,
  seller_state STRING, customer_city STRING, customer_state STRING)
PARTITIONED BY (year INT, month INT)
STORED AS PARQUET
LOCATION 'hdfs://namenode:9000/ecommerce/processed/order_events';

CREATE EXTERNAL TABLE IF NOT EXISTS dim_products (
  product_id STRING, category STRING, weight_g INT)
STORED AS PARQUET
LOCATION 'hdfs://namenode:9000/ecommerce/processed/dim_products';

CREATE EXTERNAL TABLE IF NOT EXISTS dim_sellers (
  seller_id STRING, seller_city STRING, seller_state STRING)
STORED AS PARQUET
LOCATION 'hdfs://namenode:9000/ecommerce/processed/dim_sellers';

CREATE EXTERNAL TABLE IF NOT EXISTS dim_customers (
  customer_id STRING, customer_city STRING, customer_state STRING)
STORED AS PARQUET
LOCATION 'hdfs://namenode:9000/ecommerce/processed/dim_customers';

CREATE EXTERNAL TABLE IF NOT EXISTS fx_rates (
  `date` STRING, usd_brl DOUBLE)
STORED AS PARQUET
LOCATION 'hdfs://namenode:9000/ecommerce/processed/fx_rates';

MSCK REPAIR TABLE sales_items;
MSCK REPAIR TABLE order_events;

SHOW TABLES;
SELECT * FROM dim_sellers LIMIT 5;
SELECT * FROM sales_items LIMIT 3;