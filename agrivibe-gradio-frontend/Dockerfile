# Project : AgriVibes MCP Multi Agent Orchestration
# Maintained By : D.K.C.N Gomes
# Year : 2026

# syntax=docker/dockerfile:1

FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS uv

FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    GRADIO_SERVER_NAME=0.0.0.0

WORKDIR /app

COPY --from=uv /usr/local/bin/uv /usr/local/bin/uvx /bin/

# Install locked dependencies first so source changes don't invalidate this layer.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY . .

EXPOSE 7860

CMD ["uv", "run", "--frozen", "--no-sync", "python", "app.py"]