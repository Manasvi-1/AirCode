FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AIRCODE_PHONE_HOME=0 \
    AIRCODE_NETWORK_MODE=airgap \
    AIRCODE_BIND_HOST=0.0.0.0 \
    AIRCODE_PORT=8080 \
    AIRCODE_AUDIT_PATH=/var/log/aircode/audit.jsonl \
    AIRCODE_RAG_PATH=/var/lib/aircode/lancedb

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY aircode_gateway ./aircode_gateway

RUN mkdir -p /var/log/aircode /var/lib/aircode/lancedb \
    && useradd --create-home --uid 10001 aircode \
    && chown -R aircode:aircode /var/log/aircode /var/lib/aircode /app

USER aircode
EXPOSE 8080

CMD ["uvicorn", "aircode_gateway.main:app", "--host", "0.0.0.0", "--port", "8080"]
