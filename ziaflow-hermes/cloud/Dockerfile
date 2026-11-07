# Dockerfile for 24/7 Cloud Hermes Agent (Telegram Gateway)
FROM python:3.12-slim

# Install system utilities and Git
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    build-essential \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Clone Hermes Agent repository
RUN git clone https://github.com/NousResearch/hermes-agent.git /app/hermes-agent

# Install Python dependencies
WORKDIR /app/hermes-agent
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -e .

# Create symlink for global hermes command
RUN ln -s /app/hermes-agent/bin/hermes /usr/local/bin/hermes || true

# Set environment
ENV PYTHONUNBUFFERED=1
ENV HERMES_HOME=/root/.hermes

# Volume mount point for persistent configuration, memory, and database
VOLUME ["/root/.hermes"]

WORKDIR /root

# Default command: launch the messaging gateway (Telegram)
CMD ["hermes", "gateway"]
