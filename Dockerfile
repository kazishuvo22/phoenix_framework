# Multi-stage Dockerfile for Phoenix Job Server Framework

FROM python:3.11-slim as base

RUN apt-get update && apt-get install -y \
    build-essential curl git && \
    rm -rf /var/lib/apt/lists/*

RUN pip install uv

WORKDIR /app

# Stage 2: Builder
FROM base as builder

COPY pyproject.toml ./
COPY packages/ ./packages/

# Copy modules directory
COPY modules/ ./modules/ 

# Create venv and install framework packages
RUN uv venv
RUN . .venv/bin/activate && \
    uv pip install -e packages/core && \
    uv pip install -e packages/cli && \
    uv pip install -e packages/api && \
    uv pip install requests prometheus-client

# Install all modules from modules/ directory
RUN . .venv/bin/activate && \
    if [ -d "modules" ]; then \
        for module_dir in modules/*/; do \
            if [ -f "$module_dir/pyproject.toml" ]; then \
                echo "Installing module: $module_dir"; \
                uv pip install -e "$module_dir" || echo "Failed to install $module_dir"; \
            fi \
        done \
    fi

# Stage 3: Worker
FROM base as worker

COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/packages /app/packages
COPY --from=builder /app/modules /app/modules

ENV PATH="/app/.venv/bin:$PATH"
ENV CELERY_BROKER_URL="redis://redis:6379/0"
ENV CELERY_RESULT_BACKEND="redis://redis:6379/0"

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD celery -A job_server_core.celery_app inspect ping || exit 1

CMD ["celery", "-A", "job_server_core.celery_app", "worker", "--concurrency=4", "-l", "info"]

# Stage 4: Beat
FROM base as beat

COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/packages /app/packages
COPY --from=builder /app/modules /app/modules

ENV PATH="/app/.venv/bin:$PATH"
ENV CELERY_BROKER_URL="redis://redis:6379/0"
ENV CELERY_RESULT_BACKEND="redis://redis:6379/0"

CMD ["celery", "-A", "job_server_core.celery_app", "beat", "-l", "info"]

# Stage 5: API
FROM base as api

COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/packages /app/packages
COPY --from=builder /app/modules /app/modules

ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health', timeout=5)" || exit 1

CMD ["python", "-m", "uvicorn", "job_server_api.main:app", "--host", "0.0.0.0", "--port", "8000"]

# Stage 6: Development
FROM base as development

RUN apt-get update && apt-get install -y redis-tools postgresql-client vim && \
    rm -rf /var/lib/apt/lists/*

COPY . /app/

RUN uv venv && . .venv/bin/activate && \
    uv pip install -e packages/core && \
    uv pip install -e packages/cli && \
    uv pip install -e packages/api && \
    uv pip install -e ".[test,dev]" || true

RUN . .venv/bin/activate && \
    if [ -d "modules" ]; then \
        for module_dir in modules/*/; do \
            if [ -f "$module_dir/pyproject.toml" ]; then \
                uv pip install -e "$module_dir" || true; \
            fi \
        done \
    fi

ENV PATH="/app/.venv/bin:$PATH"

CMD ["/bin/bash"]
