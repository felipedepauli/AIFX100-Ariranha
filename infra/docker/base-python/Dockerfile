FROM python:3.12-slim AS base

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_SYSTEM_PYTHON=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN groupadd --gid 1000 ariranha && \
    useradd --uid 1000 --gid ariranha --shell /bin/bash --create-home ariranha

WORKDIR /app

# Copy workspace root config and lock
COPY pyproject.toml uv.lock* ./
COPY ruff.toml ./

# Copy shared libs
COPY libs/ libs/

# Install workspace dependencies
RUN uv sync --no-dev --no-install-project || true

USER ariranha
