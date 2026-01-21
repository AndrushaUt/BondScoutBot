#!/bin/bash

set -e

echo "============================================================"
echo "  BondScout Bot - Safe Update"
echo "============================================================"
echo ""

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

if ! systemctl is-active --quiet bondscout; then
    echo "⚠️  Bot is not running"
    echo "   Start it with: sudo systemctl start bondscout"
    exit 1
fi

echo "📊 Current bot status:"
systemctl status bondscout --no-pager | head -n 5
echo ""

echo "📝 Recent bot activity (last 20 lines):"
journalctl -u bondscout -n 20 --no-pager | grep -E "(find|user|token|bond)" || echo "   No recent activity"
echo ""

read -p "❓ Continue with update? Bot will restart. [y/N]: " -n 1 -r
echo ""
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Update cancelled"
    exit 0
fi

echo ""
echo "🔄 Starting update process..."
echo ""

if [ -f "$SCRIPT_DIR/requirements.txt" ]; then
    echo "📦 Checking dependencies..."
    source "$SCRIPT_DIR/venv/bin/activate"
    pip install -r "$SCRIPT_DIR/requirements.txt" --quiet --upgrade
    echo "✅ Dependencies up to date"
fi

echo ""
echo "🔄 Reloading systemd configuration..."
sudo systemctl daemon-reload

echo "🔄 Restarting bot (graceful shutdown timeout: 35s)..."
sudo systemctl restart bondscout

sleep 2

if systemctl is-active --quiet bondscout; then
    echo ""
    echo "============================================================"
    echo "  ✅ Bot updated and restarted successfully!"
    echo "============================================================"
    echo ""
    echo "📊 New status:"
    systemctl status bondscout --no-pager | head -n 5
    echo ""
    echo "📝 View live logs:"
    echo "   sudo journalctl -u bondscout -f"
else
    echo ""
    echo "============================================================"
    echo "  ❌ Bot failed to start!"
    echo "============================================================"
    echo ""
    echo "📝 Check logs for errors:"
    echo "   sudo journalctl -u bondscout -n 50"
    exit 1
fi

