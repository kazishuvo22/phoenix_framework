# Multi-stage Dockerfile for nn_project

# Stage 1: Base image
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

WORKDIR /app

# Stage 2: Builder
FROM base as builder

# Copy project files
COPY pyproject.toml ./
COPY modules/ ./modules/
COPY settings.toml ./

# Install dependencies
RUN uv venv
RUN . .venv/bin/activate && \
    uv pip install -e . && \
    for module in modules/*; do \
        if [ -f "$module/pyproject.toml" ]; then \
            uv pip install -e "$module"; \
        fi; \
    done

# Stage 3: Worker
FROM base as worker

COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app /app

ENV PATH="/app/.venv/bin:$PATH"
ENV JOB_SERVER_CONFIG="/app/settings.toml"

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD celery -A job_server_core.celery_app inspect ping || exit 1

CMD ["job-server", "worker"]

# Stage 4: API
FROM base as api

COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app /app

ENV PATH="/app/.venv/bin:$PATH"
ENV JOB_SERVER_CONFIG="/app/settings.toml"

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["job-server", "api", "--host", "0.0.0.0", "--port", "8000"]
