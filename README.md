# Big Data Batch Pipeline for E-Commerce Data Processing

**An end-to-end Big Data pipeline using Apache NiFi, HDFS, Apache Spark, Apache Hive, and Apache Airflow.**

## Overview

This project focuses on the design and implementation of an automated **Batch Big Data pipeline** for processing e-commerce data from multiple sources and formats.

The pipeline covers the main stages of a data engineering workflow: ingestion, distributed storage, data cleaning, transformation, orchestration, and analytical querying.

The solution combines several Apache technologies to build a structured and reproducible data processing workflow.

## Architecture

```text
         Data Sources
      ┌──────────────────┐
      │ CSV Files        │
      │ JSON Files       │
      │ REST API         │
      └────────┬─────────┘
               │
               ▼
        Apache NiFi
      Data Ingestion
       (Manual Start)
               │
               ▼
          HDFS - RAW
        Raw Data Storage
               │
               ▼
       Apache Spark
          PySpark
    Cleaning & Transformation
     5 Broadcast Joins
               │
               ▼
       HDFS - PROCESSED
        Parquet Datasets
               │
               ▼
          Apache Hive
      External Tables & SQL
        Analytical Queries

       Apache Airflow
       DAG Orchestration
    (Downstream Processing)
```

**Important:** NiFi ingestion flows are executed manually and are not integrated into the Airflow DAG. Airflow orchestrates the downstream processing stages after raw data is available in HDFS.

## Technologies Used

| Technology | Role |
|---|---|
| Apache NiFi | Data ingestion and flow management |
| HDFS | Raw and processed data storage |
| Apache Spark | Distributed data processing |
| PySpark | Data cleaning and transformation |
| Parquet | Columnar storage format |
| Apache Hive | External tables and analytical SQL queries |
| Apache Airflow | Workflow orchestration and monitoring |
| Docker Compose | Containerized environment |
| Python | Data generation and processing scripts |
| WSL / Ubuntu | Development environment |

## Data Sources

The project combines different data sources and formats:

- **Olist E-Commerce Dataset:** Real-world e-commerce CSV files.
- **Synthetic CSV Dataset:** 2 million generated rows.
- **Synthetic JSON Dataset:** 2 million generated events distributed across four files.
- **Frankfurter API:** Exchange-rate data.

The synthetic CSV and JSON datasets are independent datasets; their order identifiers do not represent matching records.

## Data Processing Workflow

### 1. Data Ingestion – Apache NiFi

NiFi flows are configured to transfer data from different sources into HDFS.

The ingestion process handles CSV, JSON, and API-based data.

### 2. Data Storage – HDFS

Data is organized into two main layers:

- `raw/`: Original data before transformation.
- `processed/`: Cleaned and transformed datasets.

This separation preserves the original data and provides a clear processing structure.

### 3. Data Transformation – Apache Spark / PySpark

PySpark performs the main data processing operations:

- Data cleaning and preparation.
- Data type conversion.
- Data transformation.
- Five Broadcast Joins with dimension datasets.
- Output generation in Parquet format.

### 4. Analytical Storage – Apache Hive

Six external Hive tables are created from the processed Parquet datasets.

The main fact tables, `sales_items` and `order_events`, are partitioned by year and month.

The `MSCK REPAIR TABLE` command is used to synchronize the partitions available in HDFS with Hive metadata.

### 5. Workflow Orchestration – Apache Airflow

The Airflow DAG is named:

`ecommerce_pipeline`

It contains five sequential tasks:

1. `check_raw_data`
2. `spark_clean_transform`
3. `validate_processed`
4. `hive_create_tables`
5. `hive_analyses`

**Airflow configuration:**
- Executor: `SequentialExecutor`
- Metadata database: SQLite
- Schedule: Daily at 02:00 UTC
- `catchup=False`

Two successful complete DAG executions were selected for the project evaluation.

## Results

### Processed Datasets

Spark generated six Parquet datasets:

| Dataset | Number of Rows |
|---|---:|
| sales_items | 2,000,000 |
| order_events | 2,000,000 |
| dim_customers | 99,441 |
| dim_products | 32,951 |
| dim_sellers | 3,095 |
| fx_rates | 1 |

### Storage Optimization

The conversion to Parquet reduced the size of the two main datasets:

| Format | Original Size | Parquet Size | Reduction |
|---|---:|---:|---:|
| CSV | 319.6 MB | 274.5 MB | ~14% |
| JSON | 702.7 MB | 286.4 MB | ~59% |

Parquet provides columnar storage and compression, making it suitable for analytical workloads.

### Hive Analytical Queries

Five SQL queries were implemented to analyze:

1. Revenue by product category (Top 10).
2. Revenue by customer state (Top 10).
3. Monthly revenue evolution.
4. Order status distribution.
5. Payment methods and average installments.

The analytical results are illustrative because a significant portion of the datasets is synthetic.

### Airflow Execution

The two selected successful executions completed all five DAG tasks:

- Scheduled execution: **25 min 08 sec**
- Manual execution: **16 min 43 sec**

The Spark transformation task was the longest task in both executions.

## Project Structure

```text
BIGDATA_PROJECT14/
│
├── airflow/
│   ├── dags/
│   ├── logs/
│   └── plugins/
│
├── data/
│   ├── raw/
│   │   ├── olist/
│   │   ├── csv_big/
│   │   └── json/
│   │
│   └── processed/
│
├── nifi/
├── spark/
├── hive/
├── config/
├── scripts/
├── docker-data/
│
└── docker-compose.yml
```

## Running the Environment

### Prerequisites

- Docker Engine
- Docker Compose
- WSL 2 / Ubuntu (for the development environment)
- Sufficient RAM and disk space

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd BIGDATA_PROJECT14
```

### 2. Start the services

```bash
docker compose up -d
```

### 3. Check running containers

```bash
docker compose ps
```

### 4. Access the interfaces

| Service | Address |
|---|---|
| Airflow | http://localhost:8080 |
| HDFS NameNode | http://localhost:9870 |
| HDFS DataNode | http://localhost:9864 |
| NiFi | https://localhost:8443/nifi |
| Hive UI | http://localhost:10002 |

Service authentication may depend on the local configuration.

### 5. Inspect HDFS

```bash
docker compose exec namenode hdfs dfs -ls /ecommerce
```

List raw data:

```bash
docker compose exec namenode hdfs dfs -ls /ecommerce/raw
```

List processed data:

```bash
docker compose exec namenode hdfs dfs -ls /ecommerce/processed
```

### 6. Monitor Airflow

```bash
docker compose exec airflow airflow dags list
```

List DAG tasks:

```bash
docker compose exec airflow airflow tasks list ecommerce_pipeline
```

The NiFi ingestion flows must be started separately through the NiFi interface.

## Limitations

The project has several limitations:

- A single-node environment was used; multi-node scalability and fault tolerance were not evaluated.
- A significant portion of the data is synthetic.
- NiFi ingestion is not yet integrated into Airflow orchestration.
- Performance evaluation is based on two selected successful DAG executions.
- The exchange-rate dataset does not provide historical rate tracking.
- The pipeline operates in Batch mode, without continuous streaming.

## Future Improvements

Potential improvements include:

- Integrating NiFi flows into the Airflow orchestration workflow.
- Deploying the solution on a multi-node Hadoop/Spark cluster.
- Performing reproducible performance benchmarks with larger datasets.
- Using larger real-world datasets.
- Improving data quality validation and monitoring.
- Adding historical exchange-rate tracking.

## Key Takeaways

This project provided practical experience in designing and implementing a complete Big Data Batch pipeline.

It demonstrates the integration of multiple data engineering technologies, covering ingestion, storage, transformation, orchestration, and analytical processing.

**Project Focus:** Big Data Engineering | Batch Processing | Data Pipelines | Data Orchestration | Distributed Data Processing

---

*Developed as part of a Master's SID academic project.*
