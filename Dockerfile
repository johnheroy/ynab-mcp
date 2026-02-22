FROM python:3.11-slim

WORKDIR /app

# Install dependencies first for better layer caching
COPY pyproject.toml ./
RUN pip install --no-cache-dir .

# Copy the HTTP wrapper
COPY app.py ./

# Render sets PORT env var (default 10000 for private services)
ENV PORT=10000
EXPOSE 10000

# Use shell form so $PORT is expanded at runtime
CMD uvicorn app:app --host 0.0.0.0 --port $PORT
