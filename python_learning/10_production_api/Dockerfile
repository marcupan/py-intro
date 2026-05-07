# Stage 1: base image with uv installed
FROM python:3.12-slim AS base
WORKDIR /app
RUN pip install --no-cache-dir uv

# Stage 2: resolve and install production dependencies
FROM base AS deps
COPY pyproject.toml .
RUN uv sync --no-dev

# Stage 3: final runtime image
FROM deps AS final
COPY src/ ./src/

# Expose the API port
EXPOSE 8000

CMD ["uv", "run", "uvicorn", "production_api.routes:app", \
     "--host", "0.0.0.0", "--port", "8000"]
