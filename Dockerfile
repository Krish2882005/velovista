# ---- Base Stage ----
FROM python:3.11-slim-bookworm AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_USER=1 \
    PATH="/home/app/.local/bin:${PATH}" \
    APP_HOME=/app
ENV PYTHONPATH=${APP_HOME}

WORKDIR ${APP_HOME}

RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq5 ca-certificates \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd -r app && useradd -r -g app -d /home/app -m app
RUN chown app:app ${APP_HOME}


# ---- Builder Stage ----
FROM base AS builder

ENV PATH="/root/.local/bin:${PATH}"

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir "pdm>=2.0"

COPY pyproject.toml pdm.lock ./

RUN pdm export --production --no-hashes -o requirements.txt


# ---- Web Runtime Stage ----
FROM base AS web

COPY --from=builder ${APP_HOME}/requirements.txt .

USER app

RUN pip install --no-cache-dir -r requirements.txt && rm requirements.txt

COPY --chown=app:app . .

CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]


# ---- Worker Runtime Stage ----
FROM base AS worker

COPY --from=builder ${APP_HOME}/requirements.txt .

USER app

RUN pip install --no-cache-dir -r requirements.txt && rm requirements.txt

COPY --chown=app:app . .

CMD ["celery", "-A", "app.worker.celery_app", "worker", "--loglevel=info"]
