# Environnement Python de référence (décision D-18).
# Construction depuis requirements.lock s'il existe, sinon résolution depuis requirements.in
# (première construction, suivie de « pip freeze > requirements.lock »).
FROM python:3.12.10-slim-bookworm

# libgomp1 : LightGBM ; git : tests du garde-fou de publication
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 git \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DEFAULT_TIMEOUT=120 \
    PIP_RETRIES=10 \
    PYTHONPATH=/app/src

WORKDIR /app
COPY requirements.in requirements.lock* ./
RUN if [ -s requirements.lock ]; then \
        pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock; \
    else \
        pip install torch --index-url https://download.pytorch.org/whl/cpu \
        && pip install -r requirements.in; \
    fi
