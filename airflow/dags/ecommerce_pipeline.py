from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator


def on_failure(context):
    ti = context["task_instance"]
    msg = f"ECHEC : dag={ti.dag_id} tache={ti.task_id} essai={ti.try_number} date={context['logical_date']}"
    print(msg)
    with open("/opt/airflow/logs/alerts.log", "a") as f:
        f.write(msg + "\n")


default_args = {
    "owner": "fatima",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
    "on_failure_callback": on_failure,
}

BEELINE = "docker exec hive beeline -u jdbc:hive2://localhost:10000 -f"

with DAG(
    dag_id="ecommerce_pipeline",
    description="Raw HDFS -> Spark (nettoyage) -> Hive (tables et analyses)",
    start_date=datetime(2026, 12, 1),
    schedule="0 2 * * *",       # tous les jours à 02:00
    catchup=False,
    default_args=default_args,
    tags=["bigdata", "ecommerce"],
) as dag:

    check_raw = BashOperator(
        task_id="check_raw_data",
        bash_command=(
            "docker exec namenode hdfs dfsadmin -safemode wait && "
            "docker exec namenode hdfs dfs -test -e /ecommerce/raw/csv/big/order_items_big.csv && "
            "docker exec namenode hdfs dfs -test -e /ecommerce/raw/json && "
            "docker exec namenode hdfs dfs -test -e /ecommerce/raw/csv/olist && "
            "echo 'Données brutes présentes'"
        ),
    )

    spark_job = BashOperator(
        task_id="spark_clean_transform",
        bash_command=(
            "docker exec spark /opt/spark/bin/spark-submit --master local[4] "
            "--driver-memory 3g --conf spark.hadoop.dfs.replication=1 "
            "/opt/spark-apps/jobs/clean_transform.py"
        ),
        execution_timeout=timedelta(minutes=30),
    )

    check_output = BashOperator(
        task_id="validate_processed",
        bash_command=(
            "docker exec namenode hdfs dfs -test -e /ecommerce/processed/sales_items/_SUCCESS && "
            "docker exec namenode hdfs dfs -test -e /ecommerce/processed/order_events/_SUCCESS && "
            "echo 'Sorties Spark valides'"
        ),
    )

    hive_tables = BashOperator(
        task_id="hive_create_tables",
        bash_command=BEELINE + " /opt/hive-sql/create_tables.sql",
    )

    hive_analyses = BashOperator(
        task_id="hive_analyses",
        bash_command=BEELINE + " /opt/hive-sql/analyses.sql",
    )

    check_raw >> spark_job >> check_output >> hive_tables >> hive_analyses