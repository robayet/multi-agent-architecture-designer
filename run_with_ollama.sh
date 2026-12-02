#!/bin/bash

# Run with Local Ollama Configuration
echo "🚀 Setting up Local Ollama for document quality generation..."
echo "=========================================="

# Load environment variables from .env file
set -a
source .env
set +a

# Override LLM provider to use Ollama
export LLM_PROVIDER=ollama
export LLM_MODEL=llama3.1:8b
export LLM_TEMPERATURE=0.5
export LLM_MAX_TOKENS=8192

# Confluence SSO Authentication Setup (using .env configuration)
echo "🔐 Setting up Confluence SSO authentication..."

# Load Confluence configuration from .env file
# These values are already configured in .env for SSO authentication
export CONFLUENCE_URL="${CONFLUENCE_URL:-https://confluence.example.com/}"
export CONFLUENCE_USERNAME="${CONFLUENCE_USERNAME:-user@example.com}"

echo "📋 Using Confluence SSO configuration from .env file"
echo "   URL: $CONFLUENCE_URL"
echo "   Username: $CONFLUENCE_USERNAME"

# WebDriver configuration for Edge
export SELENIUM_WEBDRIVER_PATH="./msedgedriver"
export WEBDRIVER_HEADLESS=true
export WEBDRIVER_PATH="./msedgedriver"

echo "✅ Ollama Configuration:"
echo "  Provider: $LLM_PROVIDER"
echo "  Model: $LLM_MODEL"
echo "  Temperature: $LLM_TEMPERATURE"
echo "  Max Tokens: $LLM_MAX_TOKENS"
echo "  Base URL: $OLLAMA_BASE_URL"

echo "✅ Confluence SSO Configuration:"
echo "  URL: $CONFLUENCE_URL"
echo "  Username: $CONFLUENCE_USERNAME"
echo "  Authentication: SSO (no API token needed)"
echo "  WebDriver: $SELENIUM_WEBDRIVER_PATH"
echo "  Headless Mode: $WEBDRIVER_HEADLESS"

echo ""
echo "🔍 Checking Ollama connectivity..."
# Check if Ollama is running
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✅ Ollama service is running"
    echo "Available models:"
    curl -s http://localhost:11434/api/tags | grep -o '"name":"[^"]*"' | cut -d'"' -f4
else
    echo "❌ Ollama service is not running"
    echo "Please start Ollama with: ollama serve"
    echo "And ensure llama3.1:8b model is available: ollama pull llama3.1:8b"
    exit 1
fi

echo ""
echo "=========================================="
echo "🔥 Running multi-agent system with Local Ollama..."
echo "=========================================="

# Run with markdown format (better for reading)
python main.py run --config config.json --format md

echo ""
echo "✅ Document generation completed with Ollama!"
echo ""
echo "📄 Generated files:"
ls -la output/*.md output/*.pdf 2>/dev/null || echo "No output files found"
