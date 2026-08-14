# syntax=docker/dockerfile:1.7

ARG PYTHON_VERSION=3.13
ARG UV_VERSION=0.9.18

FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv

FROM python:${PYTHON_VERSION}-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/app/.venv \
    PATH="/app/.venv/bin:$PATH"

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 1000 app

COPY --from=uv /uv /uvx /bin/

WORKDIR /app

FROM base AS project

COPY pyproject.toml uv.lock README.md ./
COPY src ./src

FROM project AS runtime-dependencies

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-group benchmarks --no-editable

FROM project AS development-dependencies

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --group dev --no-group benchmarks

FROM base AS development

COPY --from=development-dependencies --chown=app:app /app/.venv /app/.venv
COPY --chown=app:app pyproject.toml uv.lock README.md ./
COPY --chown=app:app src ./src
COPY --chown=app:app experiments ./experiments
COPY --chown=app:app scripts ./scripts
COPY --chown=app:app tests ./tests

RUN mkdir -p data results && chown app:app /app data results

USER app

CMD ["bash"]

FROM development AS test

RUN --mount=type=cache,target=/home/app/.cache/uv,uid=1000,gid=1000 \
    uv sync --frozen --group dev --group benchmarks

CMD ["pytest", "-q", "-o", "cache_dir=/tmp/pytest_cache"]

FROM base AS runtime

COPY --from=runtime-dependencies --chown=app:app /app/.venv /app/.venv

USER app

CMD ["python"]
