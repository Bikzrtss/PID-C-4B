FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/workspace

WORKDIR /workspace
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir cryptography==43.0.3

COPY src/app ./app
COPY src/dags ./dags
COPY tests ./tests
COPY .env.example ./
COPY docker-compose.yml ./
COPY vercel.json ./
COPY public ./public
RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /data/manifests \
    && chown -R appuser:appuser /workspace /data
USER appuser
