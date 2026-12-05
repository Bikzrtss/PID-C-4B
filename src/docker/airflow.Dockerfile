FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AIRFLOW_HOME=/opt/airflow \
    PYTHONPATH=/opt/airflow

ARG AIRFLOW_VERSION=2.10.5
ARG AIRFLOW_CONSTRAINTS=https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.11.txt

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    "apache-airflow==${AIRFLOW_VERSION}" \
    --constraint "${AIRFLOW_CONSTRAINTS}" \
    && pip install --no-cache-dir \
    pandas==2.2.3 \
    pymongo==4.10.1 \
    PyMySQL==1.1.1 \
    cryptography==43.0.3 \
    psycopg2-binary==2.9.10 \
    pendulum==3.0.0

RUN useradd --create-home --home-dir /opt/airflow --uid 50000 --gid 0 airflow \
    && mkdir -p /opt/airflow/dags /opt/airflow/app /opt/airflow/logs /data \
    && chown -R 50000:0 /opt/airflow /data

COPY --chown=50000:0 src/app /opt/airflow/app
COPY --chown=50000:0 src/dags /opt/airflow/dags

RUN printf '#!/usr/bin/env bash\nset -e\nif [ "${1}" = "version" ] && [ "${_AIRFLOW_DB_MIGRATE}" = "true" ]; then\n  airflow db migrate\n  if [ "${_AIRFLOW_WWW_USER_CREATE}" = "true" ]; then\n    airflow users create --username "${_AIRFLOW_WWW_USER_USERNAME:-admin}" --password "${_AIRFLOW_WWW_USER_PASSWORD:-admin}" --firstname "${_AIRFLOW_WWW_USER_FIRSTNAME:-PID}" --lastname "${_AIRFLOW_WWW_USER_LASTNAME:-Admin}" --role Admin --email "${_AIRFLOW_WWW_USER_EMAIL:-admin@example.local}" || airflow users reset-password --username "${_AIRFLOW_WWW_USER_USERNAME:-admin}" --password "${_AIRFLOW_WWW_USER_PASSWORD:-admin}" || true\n  fi\nfi\nexec airflow "$@"\n' > /entrypoint.sh \
    && chmod +x /entrypoint.sh

WORKDIR /opt/airflow
USER 50000:0
ENTRYPOINT ["/entrypoint.sh"]
