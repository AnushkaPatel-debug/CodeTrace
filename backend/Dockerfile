# Lightweight Python base image
FROM python:3.13-slim

# Python runtime configuration
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install Git
RUN apt-get update && \
    apt-get install -y --no-install-recommends git && \
    rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Create a dedicated non-root user
RUN groupadd --gid 10001 codetrace && \
    useradd --uid 10001 --gid 10001 \
    --create-home codetrace

# Copy application source code
COPY --chown=codetrace:codetrace app/ ./app/

# Trust only our designated repository mount
RUN git config --system --add safe.directory /repo

# Switch to non-root user
USER codetrace

EXPOSE 8001

# Start FastAPI
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]