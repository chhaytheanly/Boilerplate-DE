FROM apache/airflow:2.10.5-python3.11

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        openjdk-17-jre-headless \
        git \
        curl && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="${JAVA_HOME}/bin:${PATH}"

WORKDIR /opt/airflow

COPY --chown=airflow:root requirements.txt /tmp/requirements.txt
COPY --chown=airflow:root src/ /opt/airflow/

USER airflow

RUN python -m pip install --no-cache-dir "pyspark==3.5.5" -r /tmp/requirements.txt
