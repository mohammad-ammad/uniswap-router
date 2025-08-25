#!/bin/bash

# Python Uniswap Swapper Setup Script
echo "🐍 Setting up Python Uniswap Swapper..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "⬇️  Installing Python dependencies..."
pip install -r requirements.txt

# Copy .env file if it doesn't exist
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        cp .env.example .env
        echo "📄 Created .env file from .env.example"
        echo "⚠️  Please edit .env file with your actual values"
    else
        echo "❌ No .env.example file found"
    fi
fi

echo "✅ Python setup complete!"
echo ""
echo "🚀 To run the Python swapper:"
echo "   1. Activate virtual environment: source venv/bin/activate"
echo "   2. Run the script: python swap_python.py"
echo ""
echo "📝 Make sure to configure your .env file with:"
echo "   - PRIVATE_KEY (your wallet private key)"
echo "   - RPC_URL (Sepolia RPC endpoint)"
echo "   - WALLET_ADDRESS (your wallet address)"
