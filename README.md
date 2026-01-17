# Multi-stage Dockerfile for Phoenix Job Server Framework

# Stage 1: Base image with Python and uv
FROM python:3.11-slim as base

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:$PATH"

# Set working directory
WORKDIR /app

# Stage 2: Builder
FROM base as builder

# Copy workspace configuration
COPY pyproject.toml ./
COPY packages/ ./packages/

# Install dependencies
RUN uv venv
RUN . .venv/bin/activate && \
    uv pip install -e packages/core && \
    uv pip install -e packages/cli && \
    uv pip install -e packages/api

# Stage 3: Worker image
FROM base as worker

# Copy virtual environment from builder
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/packages /app/packages

# Copy settings
COPY settings.toml /app/settings.toml

ENV PATH="/app/.venv/bin:$PATH"
ENV JOB_SERVER_CONFIG="/app/settings.toml"

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD celery -A job_server_core.celery_app inspect ping || exit 1

# Run worker
CMD ["job-server", "worker", "--concurrency=4"]

# Stage 4: API image
FROM base as api

# Copy virtual environment from builder
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/packages /app/packages

# Copy settings
COPY settings.toml /app/settings.toml

ENV PATH="/app/.venv/bin:$PATH"
ENV JOB_SERVER_CONFIG="/app/settings.toml"

EXPOSE 8000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run API
CMD ["job-server", "api", "--host", "0.0.0.0", "--port", "8000"]

# Stage 5: Development image
FROM base as development

# Install additional dev tools
RUN apt-get update && apt-get install -y \
    redis-tools \
    postgresql-client \
    vim \
    && rm -rf /var/lib/apt/lists/*

# Copy everything
COPY . /app/

# Install in editable mode with dev dependencies
RUN . .venv/bin/activate && \
    uv sync --all-extras

ENV PATH="/app/.venv/bin:$PATH"

# Default command
CMD ["/bin/bash"]
