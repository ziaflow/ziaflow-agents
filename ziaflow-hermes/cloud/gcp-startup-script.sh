#!/bin/bash
# GCP Compute Engine Startup Script for Ziaflow Hermes Agent
# Automatically runs on first boot of the e2-micro VM

set -e
export DEBIAN_FRONTEND=noninteractive

echo "=== 1. System Updates & Dependencies ==="
apt-get update && apt-get install -y --no-install-recommends \
    git \
    python3 \
    python3-pip \
    python3-venv \
    curl \
    ca-certificates

echo "=== 2. Setting Up Python Environment ==="
mkdir -p /opt/hermes
cd /opt/hermes
python3 -m venv venv
source venv/bin/activate

echo "=== 3. Installing Hermes Agent ==="
if [ ! -d "/opt/hermes/hermes-agent" ]; then
    git clone https://github.com/NousResearch/hermes-agent.git /opt/hermes/hermes-agent
fi
cd /opt/hermes/hermes-agent
pip install --upgrade pip
pip install -e .

ln -sf /opt/hermes/venv/bin/hermes /usr/local/bin/hermes

echo "=== 4. Setting Up Configuration Directories ==="
mkdir -p /root/.hermes/profiles
mkdir -p /root/.hermes/skills
mkdir -p /root/.hermes/memories

echo "=== 5. Creating systemd Service ==="
cat << 'EOF' > /etc/systemd/system/hermes-gateway.service
[Unit]
Description=Hermes Agent 24/7 Cloud Gateway (Telegram)
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root
EnvironmentFile=/root/.hermes/.env
ExecStart=/usr/local/bin/hermes gateway
Restart=always
RestartSec=10
StandardOutput=append:/var/log/hermes-gateway.log
StandardError=append:/var/log/hermes-gateway-error.log

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
echo "=== GCP Startup Script Finished ==="
