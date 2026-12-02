#!/bin/bash

# Multi-Agent LLM System Setup Script

echo "🚀 Setting up Multi-Agent LLM System..."

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📚 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p sample_data
mkdir -p output
mkdir -p templates

# Copy environment template
echo "⚙️  Setting up environment configuration..."
cp .env.example .env

# Create sample configuration
echo "📋 Creating sample configuration..."
python main.py create-config

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys and configurations"
echo "2. Run the example: python example.py"
echo "3. Or run with sample config: python main.py --sample"
echo ""
echo "For help: python main.py --help"
