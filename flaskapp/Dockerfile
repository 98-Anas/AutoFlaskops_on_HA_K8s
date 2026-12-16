FROM python:3.13-slim

RUN pip install --no-cache-dir uv==0.11.32
WORKDIR /app

# Install locked dependencies first so code changes reuse this layer
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-cache

COPY . .
ENV PATH="/app/.venv/bin:$PATH"

RUN useradd --system --no-create-home app && chown -R app /app
USER app

EXPOSE 5002
CMD ["gunicorn", "--bind", "0.0.0.0:5002", "--workers", "2", "--access-logfile", "-", "app:app"]
