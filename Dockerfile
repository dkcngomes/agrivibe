# Build one image containing all three Python applications. Each application
# keeps its own locked environment so dependency versions cannot conflict.
FROM ghcr.io/astral-sh/uv:0.13.7 AS uv

FROM python:3.12-slim-bookworm AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_CACHE_DIR=/root/.cache/uv
WORKDIR /app

COPY agrivibe-mcp-server/pyproject.toml agrivibe-mcp-server/uv.lock agrivibe-mcp-server/README.md ./mcp/
COPY agrivibe-backend-server/pyproject.toml agrivibe-backend-server/uv.lock agrivibe-backend-server/README.md ./backend/
COPY agrivibe-gradio-frontend/pyproject.toml agrivibe-gradio-frontend/uv.lock ./frontend/

RUN --mount=type=cache,target=/root/.cache/uv \
    UV_PROJECT_ENVIRONMENT=/opt/mcp-venv uv sync --project /app/mcp --locked --no-dev --no-install-project && \
    UV_PROJECT_ENVIRONMENT=/opt/backend-venv uv sync --project /app/backend --locked --no-dev --no-install-project && \
    UV_PROJECT_ENVIRONMENT=/opt/frontend-venv uv sync --project /app/frontend --locked --no-dev --no-install-project

COPY agrivibe-mcp-server/src ./mcp/src
COPY agrivibe-backend-server/src ./backend/src
COPY agrivibe-gradio-frontend/ ./frontend/

RUN --mount=type=cache,target=/root/.cache/uv \
    UV_PROJECT_ENVIRONMENT=/opt/mcp-venv uv sync --project /app/mcp --locked --no-dev --no-editable && \
    UV_PROJECT_ENVIRONMENT=/opt/backend-venv uv sync --project /app/backend --locked --no-dev --no-editable && \
    UV_PROJECT_ENVIRONMENT=/opt/frontend-venv uv sync --project /app/frontend --locked --no-dev

FROM python:3.12-slim-bookworm AS runtime
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HOME=/tmp
WORKDIR /app
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app
COPY --from=build --chown=app:app /opt/mcp-venv /opt/mcp-venv
COPY --from=build --chown=app:app /opt/backend-venv /opt/backend-venv
COPY --from=build --chown=app:app /opt/frontend-venv /opt/frontend-venv
COPY --from=build --chown=app:app /app/mcp /app/mcp
COPY --from=build --chown=app:app /app/backend /app/backend
COPY --from=build --chown=app:app /app/frontend /app/frontend
COPY --chown=app:app docker/ /app/docker/
USER app
EXPOSE 10000 8001 8000 7860
ENTRYPOINT ["/bin/bash", "/app/docker/entrypoint.sh"]
