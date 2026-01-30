# Multi-stage production-ready Dockerfile
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential libpq-dev gcc curl pkg-config libcairo2-dev libffi-dev libssl-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt /app/
ENV PIP_DEFAULT_TIMEOUT=120
RUN pip install --upgrade pip \
    && pip install --default-timeout=120 --no-cache-dir --prefix=/install -r requirements.txt

# Runtime image
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq5 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy installed deps
COPY --from=builder /install /usr/local

# Copy project files
COPY . /app/
COPY entrypoint.sh /entrypoint.sh

# Ensure log directory exists and set permissions
RUN mkdir -p /app/logs /app/staticfiles && touch /app/logs/password_codes.log && \
    chmod +x /entrypoint.sh && useradd -m appuser && \
    chown -R appuser:appuser /app /entrypoint.sh
USER appuser

# Entrypoint handles migrations & collectstatic
ENTRYPOINT ["/entrypoint.sh"]

EXPOSE 8000

CMD ["gunicorn", "evoting_system.wsgi:application", "-b", "0.0.0.0:8000", "--workers", "3", "--timeout", "90"]
