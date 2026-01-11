#!/bin/bash

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "🤖 Telegram Bot for Bond Search"
echo "======================================"
echo ""

if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found"
    echo ""
    echo "📝 Create configuration file:"
    echo "  1. cp env.example .env"
    echo "  2. nano .env"
    echo ""
    exit 1
fi

echo "✅ Configuration file .env found"

# Create or use existing venv
if [ ! -d "venv" ]; then
    echo ""
    echo "📦 Virtual environment not found, creating..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Check and install dependencies
if ! python3 -c "import aiogram" 2>/dev/null; then
    echo ""
    echo "📥 Installing dependencies..."
    pip install --upgrade pip > /dev/null 2>&1
    pip install -r requirements.txt
    echo "✅ Dependencies installed"
fi

echo ""
echo "ℹ️  This is development/testing mode"
echo "📌 For production use: sudo ./install_service.sh"
echo ""
echo "🚀 Starting bot..."
echo ""

python3 run.py

