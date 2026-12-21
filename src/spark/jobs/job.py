import argparse
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def build_spark_session() -> SparkSession:
    return (
        SparkSession.builder.appName("boilerplate-data-pipeline")
        .config("spark.sql.adaptive.enabled", "true")
        .getOrCreate()
    )


def load_or_create_data(spark: SparkSession, input_path: str):
    csv_path = Path(input_path)
    if csv_path.is_file():
        return (
            spark.read.option("header", "true")
            .option("inferSchema", "true")
            .csv(str(csv_path))
        )

    return spark.createDataFrame(
        [
            ("Alice", "Engineering", 95),
            ("Bob", "Sales", 82),
            ("Carol", "Engineering", 91),
            ("David", "Sales", 88),
        ],
        ["name", "department", "score"],
    )


def run(input_path: str, output_path: str) -> None:
    spark = build_spark_session()
    try:
        data = load_or_create_data(spark, input_path)
        summary = (
            data.groupBy("department")
            .agg(
                F.count("*").alias("employee_count"),
                F.round(F.avg("score"), 2).alias("average_score"),
            )
            .orderBy("department")
        )

        output = Path(output_path)
        output.mkdir(parents=True, exist_ok=True)
        summary.coalesce(1).write.mode("overwrite").parquet(str(output))
        summary.show(truncate=False)
        print(f"Wrote Spark output to {output}")
    finally:
        spark.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Example PySpark batch pipeline")
    parser.add_argument(
        "--input",
        default="/opt/airflow/spark/data/input.csv",
        help="Optional CSV input path",
    )
    parser.add_argument(
        "--output",
        default="/opt/airflow/spark/data/output",
        help="Parquet output directory",
    )
    args = parser.parse_args()
    run(args.input, args.output)