#!/bin/bash

# Script to install BondScout bot as systemd service
# Bot will auto-start on system boot and restart on crash

set -e

echo "============================================================"
echo "  Installing BondScout Bot as systemd service"
echo "============================================================"
echo ""

# Check root permissions
if [ "$EUID" -ne 0 ]; then 
    echo "❌ This script must be run with root privileges"
    echo "   Use: sudo ./install_service.sh"
    exit 1
fi

# Get current directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
CURRENT_USER="${SUDO_USER:-$USER}"

echo "📁 Project directory: $SCRIPT_DIR"
echo "👤 User: $CURRENT_USER"
echo ""

# Check .env file exists
if [ ! -f "$SCRIPT_DIR/.env" ]; then
    echo "⚠️  .env file not found!"
    echo ""
    echo "Create .env file before installation:"
    echo "  cp env.example .env"
    echo "  nano .env"
    echo ""
    exit 1
fi

echo "✅ .env file found"

# Create or use existing venv
if [ ! -d "$SCRIPT_DIR/venv" ]; then
    echo ""
    echo "📦 Virtual environment not found, creating..."
    sudo -u "$CURRENT_USER" python3 -m venv "$SCRIPT_DIR/venv"
    echo "✅ Virtual environment created"
fi

# Install/update dependencies
echo ""
echo "📥 Installing dependencies..."
sudo -u "$CURRENT_USER" "$SCRIPT_DIR/venv/bin/pip" install --upgrade pip > /dev/null 2>&1
sudo -u "$CURRENT_USER" "$SCRIPT_DIR/venv/bin/pip" install -r "$SCRIPT_DIR/requirements.txt"
echo "✅ Dependencies installed"

# Determine Python path
PYTHON_PATH="$SCRIPT_DIR/venv/bin/python"

# Create log directory
LOG_DIR="/var/log/bondscout"
if [ ! -d "$LOG_DIR" ]; then
    echo ""
    echo "📝 Creating log directory: $LOG_DIR"
    mkdir -p "$LOG_DIR"
    chown "$CURRENT_USER:$CURRENT_USER" "$LOG_DIR"
fi

# Create service file
SERVICE_FILE="/etc/systemd/system/bondscout.service"

echo ""
echo "📄 Creating systemd service file: $SERVICE_FILE"

cat > "$SERVICE_FILE" << EOF
[Unit]
Description=BondScout - Telegram Bot for Bond Search
After=network.target

[Service]
Type=simple
User=$CURRENT_USER
WorkingDirectory=$SCRIPT_DIR

# Load environment variables from .env file
EnvironmentFile=$SCRIPT_DIR/.env

# Start command
ExecStart=$PYTHON_PATH $SCRIPT_DIR/run.py

# Graceful shutdown settings
TimeoutStopSec=35
KillMode=mixed
KillSignal=SIGTERM

# Automatic restart on crash
Restart=always
RestartSec=10

# Restart limits (protection from infinite loop)
StartLimitInterval=200
StartLimitBurst=5

# Logging
StandardOutput=append:$LOG_DIR/bot.log
StandardError=append:$LOG_DIR/error.log

# Security
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOF

echo "✅ Service file created"

# Reload systemd
echo ""
echo "🔄 Reloading systemd..."
systemctl daemon-reload

# Enable autostart
echo "🚀 Enabling autostart..."
systemctl enable bondscout.service

echo ""
echo "============================================================"
echo "  ✅ Installation completed successfully!"
echo "============================================================"
echo ""
echo "📋 Available commands:"
echo ""
echo "  sudo systemctl start bondscout    # Start bot"
echo "  sudo systemctl stop bondscout     # Stop bot"
echo "  sudo systemctl restart bondscout  # Restart bot"
echo "  sudo systemctl status bondscout   # Bot status"
echo "  sudo journalctl -u bondscout -f   # View logs in real-time"
echo ""
echo "📝 Logs are saved to:"
echo "  $LOG_DIR/bot.log"
echo "  $LOG_DIR/error.log"
echo ""
echo "🚀 To start bot now:"
echo "  sudo systemctl start bondscout"
echo ""

