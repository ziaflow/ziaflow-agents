#!/usr/bin/env bash
# Ziaflow Hermes Cloud VPS Setup Script (Ubuntu/Debian)
# Installs Hermes Agent, configures systemd, and connects Telegram 24/7

set -e

echo "=== 1. Updating System & Installing Prerequisites ==="
apt-get update && apt-get install -y git python3 python3-pip python3-venv curl ca-certificates

echo "=== 2. Setting Up Python Virtual Environment ==="
mkdir -p /opt/hermes
cd /opt/hermes
python3 -m venv venv
source venv/bin/activate

echo "=== 3. Installing Hermes Agent from Git ==="
if [ ! -d "/opt/hermes/hermes-agent" ]; then
    git clone https://github.com/NousResearch/hermes-agent.git /opt/hermes/hermes-agent
fi
cd /opt/hermes/hermes-agent
pip install --upgrade pip
pip install -e .

# Create global symlink
ln -sf /opt/hermes/venv/bin/hermes /usr/local/bin/hermes

echo "=== 4. Setting Up Configuration Directories ==="
mkdir -p /root/.hermes/profiles
mkdir -p /root/.hermes/skills
mkdir -p /root/.hermes/memories

echo "=== 5. Installing systemd Background Service ==="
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
echo "Systemd service installed. Once you populate /root/.hermes/.env, enable and start with:"
echo "  systemctl enable --now hermes-gateway"
echo "Check logs with:"
echo "  journalctl -u hermes-gateway -f"
echo "=== Setup Script Complete ==="
