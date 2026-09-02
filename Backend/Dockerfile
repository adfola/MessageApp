# ──────────────────────────────────────────────────────────────────────────────
# MessageApp Backend — Production Dockerfile
# ──────────────────────────────────────────────────────────────────────────────
FROM python:3.12-slim AS base

# Prevent .pyc files and enable stdout logging
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# ── System dependencies ───────────────────────────────────────────────────────
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
        curl \
    && rm -rf /var/lib/apt/lists/*

# ── Python dependencies ───────────────────────────────────────────────────────
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# ── Application code ──────────────────────────────────────────────────────────
COPY app ./app
COPY main.py .

# ── Non-root user for security ────────────────────────────────────────────────
RUN groupadd -r appuser && useradd -r -g appuser appuser
RUN mkdir -p uploads/avatars && chown -R appuser:appuser /app
USER appuser

# ── Port ──────────────────────────────────────────────────────────────────────
EXPOSE 8000

# ── Health check ──────────────────────────────────────────────────────────────
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# ── Start — use multiple workers for production scaling ───────────────────────
# Workers = (2 × CPU cores) + 1 is the Gunicorn recommended formula.
# We default to 4; override at runtime via WORKERS env var.
CMD uvicorn main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers ${WORKERS:-1} \
    --loop uvloop \
    --http httptools