# Builder stage
FROM --platform=$BUILDPLATFORM python:3.13-slim AS builder

WORKDIR /app

COPY requirements.txt .

# Install dependencies in /opt/venv
RUN python3 -m venv /opt/venv && \
    /opt/venv/bin/pip install --upgrade pip && \
    /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# Runtime stage
FROM python:3.13-slim

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Copy application
COPY bot/ ./bot/

# Use virtual environment
ENV PATH="/opt/venv/bin:$PATH"

# Run
CMD ["sh", "-c", "python -m bot.bot_core.recreate_database_postgres && python -m bot"]