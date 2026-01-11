#!/bin/bash

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "🔧 BondScout Environment Setup"
echo "======================================"
echo ""

# Create venv if doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate venv
source venv/bin/activate

# Install dependencies
echo ""
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo ""
echo "✅ Dependencies installed"

# Create .env if doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "📝 Creating configuration file .env..."
    cp env.example .env
    echo "✅ File .env created"
    echo ""
    echo "⚠️  Edit .env and set TELEGRAM_BOT_TOKEN:"
    echo "   nano .env"
else
    echo ""
    echo "✅ File .env already exists"
fi

echo ""
echo "======================================"
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "  1. Edit .env (if not done yet)"
echo "  2. Run bot: ./start_bot.sh"
echo ""

