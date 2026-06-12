# ==============================================================================
# ProposalFlow AI — Backend Dockerfile
# Multi-stage build: Python 3.12-slim with PostgreSQL client libraries
# ==============================================================================

FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install system dependencies required for asyncpg / psycopg2
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies (layer-cached)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY . .

# Create runtime data directories
RUN mkdir -p data/faiss_index data/uploads data/generated

# Expose FastAPI port
EXPOSE 8000

# Run Alembic migrations then start uvicorn
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
