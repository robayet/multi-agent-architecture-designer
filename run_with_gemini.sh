#!/bin/bash

# Ensure we're using Gemini with optimal settings
echo "🚀 Setting up Gemini with optimal configuration for document quality..."

export LLM_PROVIDER=gemini
export GEMINI_API_KEY="${GEMINI_API_KEY:?Set GEMINI_API_KEY in your environment}"
export GEMINI_MODEL=gemini-1.5-flash-latest
export LLM_TEMPERATURE=0.7
export LLM_MAX_TOKENS=32768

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

echo "✅ Confluence SSO Configuration:"
echo "  URL: $CONFLUENCE_URL"
echo "  Username: $CONFLUENCE_USERNAME"
echo "  Authentication: SSO (no API token needed)"
echo "  WebDriver: $SELENIUM_WEBDRIVER_PATH"
echo "  Headless Mode: $WEBDRIVER_HEADLESS"

echo "✅ Configuration set:"
echo "  Provider: $LLM_PROVIDER" 
echo "  Model: $GEMINI_MODEL"
echo "  Temperature: $LLM_TEMPERATURE"
echo "  Max Tokens: $LLM_MAX_TOKENS"

echo ""
echo "🔥 Running multi-agent system with Gemini..."

# Run with PDF format (properly quoted)
echo "Generating PDF document..."
python main.py run --config config.json --format "pdf"

echo ""
echo "✅ Document generation completed!"
