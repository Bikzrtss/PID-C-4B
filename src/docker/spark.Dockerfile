FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/opt/fleet \
    DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends default-jre-headless curl procps \
    && rm -rf /var/lib/apt/lists/*

ENV JAVA_TOOL_OPTIONS="-Xmx384m"

RUN pip install --no-cache-dir \
    pyspark==3.5.3 \
    psycopg2-binary==2.9.10

# Pre-bundle Spark Kafka SQL connector JARs into PySpark jars folder for offline-safe startup
RUN JARS_DIR="/usr/local/lib/python3.11/site-packages/pyspark/jars" \
    && curl -fsSL -o "${JARS_DIR}/spark-sql-kafka-0-10_2.12-3.5.3.jar" \
       "https://repo1.maven.org/maven2/org/apache/spark/spark-sql-kafka-0-10_2.12/3.5.3/spark-sql-kafka-0-10_2.12-3.5.3.jar" \
    && curl -fsSL -o "${JARS_DIR}/spark-token-provider-kafka-0-10_2.12-3.5.3.jar" \
       "https://repo1.maven.org/maven2/org/apache/spark/spark-token-provider-kafka-0-10_2.12/3.5.3/spark-token-provider-kafka-0-10_2.12-3.5.3.jar" \
    && curl -fsSL -o "${JARS_DIR}/kafka-clients-3.4.1.jar" \
       "https://repo1.maven.org/maven2/org/apache/kafka/kafka-clients/3.4.1/kafka-clients-3.4.1.jar" \
    && curl -fsSL -o "${JARS_DIR}/commons-pool2-2.11.1.jar" \
       "https://repo1.maven.org/maven2/org/apache/commons/commons-pool2/2.11.1/commons-pool2-2.11.1.jar"

WORKDIR /opt/fleet
COPY src/app /opt/fleet/app
RUN useradd --create-home --uid 185 sparkuser \
    && mkdir -p /checkpoints \
    && chown -R 185:0 /checkpoints /opt/fleet
USER 185
