from datetime import datetime, timezone

from airflow import DAG
from airflow.operators.bash import BashOperator


SPARK_JOB = "/opt/airflow/spark/jobs/job.py"

with DAG(
    dag_id="data_engineering_pipeline",
    description="Example Spark pipeline orchestrated by Airflow",
    start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    tags=["example", "spark", "postgres", "minio"],
) as dag:
    run_spark_job = BashOperator(
        task_id="run_spark_job",
        bash_command=(
            "spark-submit --master spark://spark-master:7077 "
            f"{SPARK_JOB} "
            "--input /opt/airflow/spark/data/input.csv "
            "--output /opt/airflow/spark/data/output"
        ),
    )