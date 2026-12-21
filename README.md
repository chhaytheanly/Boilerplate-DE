# Airflow Ecosystem Data Engineering Pipeline

A local Docker-based boilerplate for an Airflow 2.10 pipeline that submits an
example PySpark job to a standalone Spark cluster. PostgreSQL stores Airflow
metadata and a sample analytics schema, pgAdmin provides database management,
and MinIO provides S3-compatible object storage.

## Services

| Service | Address | Purpose |
| --- | --- | --- |
| Airflow | http://localhost:8080 | Orchestrate DAGs |
| Spark master | http://localhost:8081 | Spark cluster UI |
| Spark worker | http://localhost:8082 | Worker UI |
| PostgreSQL | `localhost:5432` | Airflow metadata and analytics database |
| pgAdmin | http://localhost:5050 | PostgreSQL administration |
| MinIO API | http://localhost:9000 | S3-compatible storage API |
| MinIO console | http://localhost:9001 | Object storage UI |

## Prerequisites

- Docker Desktop or Docker Engine
- Docker Compose v2
- 8 GB RAM is recommended

## Configuration

1. Copy the example environment file:

   ```bash
   Copy-Item .env.example .env
   ```

   On Linux/macOS:

   ```bash
   cp .env.example .env
   ```

2. Replace every `change_me_*` and `replace_me_*` value in `.env`.

   Generate an Airflow Fernet key:

   ```bash
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```

   Generate a webserver secret:

   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

   If Python's `cryptography` package is unavailable locally, generate the key
   with:

   ```bash
   docker run --rm apache/airflow:2.10.5-python3.11 python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```

## Start the stack

```bash
docker compose up --build
```

For a detached stack:

```bash
docker compose up --build -d
```

The initial container creates the Airflow database, an admin user, and the
PostgreSQL `analytics.pipeline_runs` table. The example DAG is paused by
default; enable `data_engineering_pipeline` in the Airflow UI and trigger it.

## Stop the stack

```bash
docker compose down
```

To delete database, pgAdmin, and MinIO data:

```bash
docker compose down -v
```

## Add data to the Spark job

Place an optional input CSV at `src/spark/data/input.csv` with a header. The
example job expects `name`, `department`, and `score` columns. If no file exists,
it uses built-in sample rows.

Parquet output is written to `src/spark/data/output`.

Example:

```csv
name,department,score
Alice,Engineering,95
Bob,Sales,82
Carol,Engineering,91
```

## Run the pipeline manually

The DAG calls `spark-submit` against `spark://spark-master:7077`. To run the Spark
job directly in the Spark master container:

```bash
docker compose exec spark-master \
  /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  /opt/airflow/spark/jobs/job.py \
  --input /opt/airflow/spark/data/input.csv \
  --output /opt/airflow/spark/data/output
```

Note: the `src/spark/jobs` and `src/spark/data` directories are mounted into the
Airflow containers. Spark submit is executed by Airflow inside the network, and
the Spark cluster also needs to access the job and output paths.

## Database access

PostgreSQL credentials come from `.env`. In pgAdmin:

- Host: `postgres`
- Port: `5432`
- Database: `airflow`
- Username: `airflow`
- Password: value of `POSTGRES_PASSWORD`

The initialization script creates `analytics.pipeline_runs` for application
metadata.

## Project layout

```text
docker-compose.yml          Docker services
infra/Dockerfile            Airflow container image
src/airflow/dags/           Airflow DAG definitions
src/spark/jobs/             PySpark jobs
src/spark/data/             Spark input and output data
src/postgres/init/          PostgreSQL initialization SQL
src/airflow/logs/           Airflow logs
src/airflow/plugins/        Airflow plugins
requirements.txt            Python dependencies
```