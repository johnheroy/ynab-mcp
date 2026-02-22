FROM python:3.11-slim

WORKDIR /app

# Install pinned dependencies directly (no local package to build)
RUN pip install --no-cache-dir \
    "ynab-mcp-server==0.2.1" \
    "mcp==1.9.4" \
    "uvicorn==0.32.1" \
    "starlette>=0.41.0,<1.0"

# Copy the HTTP wrapper
COPY app.py ./

# Render sets PORT env var (default 10000 for private services)
ENV PORT=10000
EXPOSE 10000

# Use shell form so $PORT is expanded at runtime
CMD uvicorn app:app --host 0.0.0.0 --port $PORT
