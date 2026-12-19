#!/bin/bash
cd /mnt/e/BIGDATA_PROJECT14
ok(){ echo "[OK]  $1"; }
ko(){ echo "[KO]  $1"; }
chk(){ if [ "$2" = "$3" ]; then ok "$1 ($2)"; else ko "$1 : obtenu '$2', attendu '$3'"; fi; }
H="sudo docker exec namenode hdfs dfs"

echo "== Conteneurs"
for c in namenode datanode spark hive airflow; do
  s=$(sudo docker inspect -f '{{.State.Status}}' $c 2>/dev/null); chk "conteneur $c" "$s" "running"
done

echo "== HDFS : données brutes"
chk "fichiers Olist" "$($H -ls /ecommerce/raw/csv/olist 2>/dev/null | grep -c '\.csv')" "9"
chk "fichiers JSON" "$($H -ls /ecommerce/raw/json 2>/dev/null | grep -c 'orders_')" "4"
chk "CSV volumineux" "$($H -ls /ecommerce/raw/csv/big 2>/dev/null | grep -c 'order_items_big.csv')" "1"
n=$($H -ls /ecommerce/raw/api 2>/dev/null | grep -c 'fx_'); [ "$n" -ge 1 ] && ok "réponses API ($n fichiers)" || ko "réponses API"

echo "== HDFS : données traitées"
for t in sales_items order_events; do
  $H -test -e /ecommerce/processed/$t/_SUCCESS && ok "_SUCCESS $t" || ko "_SUCCESS $t"
done
for t in dim_customers dim_products dim_sellers fx_rates; do
  $H -test -d /ecommerce/processed/$t && ok "dossier $t" || ko "dossier $t"
done
$H -du -s -h /ecommerce/processed/* 2>/dev/null
sudo docker exec namenode hdfs dfsadmin -safemode get

echo "== Hive"
B="sudo docker exec hive beeline -u jdbc:hive2://localhost:10000 --silent=true --outputformat=csv2 -e"
chk "tables Hive" "$($B "USE ecommerce; SHOW TABLES;" 2>/dev/null | grep -v tab_name | grep -c .)" "6"
chk "partitions sales_items" "$($B "USE ecommerce; SHOW PARTITIONS sales_items;" 2>/dev/null | grep -c 'year=')" "36"
$B "USE ecommerce; SELECT 'sales_items',COUNT(*) FROM sales_items UNION ALL SELECT 'order_events',COUNT(*) FROM order_events UNION ALL SELECT 'dim_customers',COUNT(*) FROM dim_customers UNION ALL SELECT 'dim_products',COUNT(*) FROM dim_products UNION ALL SELECT 'dim_sellers',COUNT(*) FROM dim_sellers UNION ALL SELECT 'fx_rates',COUNT(*) FROM fx_rates;" 2>/dev/null

echo "== Airflow"
A="sudo docker exec airflow airflow"
$A dags list-import-errors 2>/dev/null | tail -n 2
n=$($A dags list-runs -d ecommerce_pipeline 2>/dev/null | grep -c ' success '); [ "$n" -ge 2 ] && ok "exécutions réussies ($n)" || ko "exécutions réussies ($n, attendu au moins 2)"
$A dags list-runs -d ecommerce_pipeline 2>/dev/null | head -n 8 | cut -c1-125
chk "safemode wait dans le DAG" "$(grep -c 'safemode wait' airflow/dags/ecommerce_pipeline.py)" "1"
grep -n "retries\|retry_delay\|execution_timeout\|schedule\|catchup" airflow/dags/ecommerce_pipeline.py
chk "politiques restart dans compose" "$(grep -c 'restart: unless-stopped' docker-compose.yml)" "5"
echo "entrées dans alerts.log : $(sudo docker exec airflow cat /opt/airflow/logs/alerts.log 2>/dev/null | wc -l)"

echo "== Livrables"
chk "CSV de résultats" "$(ls resultats/*.csv 2>/dev/null | wc -l)" "5"
chk "graphiques PNG" "$(ls resultats/graphiques/*.png 2>/dev/null | wc -l)" "5"
chk "scripts Python et Spark" "$(ls scripts/generate_json.py scripts/generate_csv.py spark/jobs/clean_transform.py spark/jobs/rebuild_sales.py hive/sql/create_tables.sql hive/sql/analyses.sql 2>/dev/null | wc -l)" "6"

echo "== Git"
git status -sb | head -n 6
chk ".env non suivi par Git" "$(git ls-files | grep -c '^\.env$')" "0"
