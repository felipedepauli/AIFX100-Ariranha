FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_SYSTEM_PYTHON=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN groupadd --gid 1000 ariranha && \
    useradd --uid 1000 --gid ariranha --shell /bin/bash --create-home ariranha

WORKDIR /app

COPY pyproject.toml uv.lock* ./
COPY libs/ libs/
COPY modules/api/ modules/api/

RUN uv sync --no-dev

EXPOSE 8000
USER ariranha
CMD ["uv", "run", "uvicorn", "ariranha_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
