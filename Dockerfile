FROM ghcr.io/astral-sh/uv:0.8.3 AS uv
FROM python:3.12-slim
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY src ./src
RUN uv sync --frozen --no-dev --no-editable
EXPOSE 8000
CMD ["/app/.venv/bin/uvicorn", "tma.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
