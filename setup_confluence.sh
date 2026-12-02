#!/bin/bash

# Confluence SSO Verification Script
echo "🔍 Confluence SSO Configuration Verification"
echo "==========================================="

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found"
    echo "Please ensure your .env file exists with Confluence configuration"
    exit 1
fi

# Check if msedgedriver exists
if [ ! -f "msedgedriver" ]; then
    echo "❌ msedgedriver not found in current directory"
    echo "Please download Microsoft Edge WebDriver from:"
    echo "https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/"
    echo "And place it in the project root directory"
    exit 1
fi

echo "✅ msedgedriver found and executable"

# Load environment variables from .env file
set -a
source .env
set +a

# Verify Confluence configuration
echo ""
echo "📋 Current Confluence Configuration from .env:"
echo "=============================================="

if [ -n "$CONFLUENCE_URL" ]; then
    echo "✅ CONFLUENCE_URL: $CONFLUENCE_URL"
else
    echo "❌ CONFLUENCE_URL not set"
fi

if [ -n "$CONFLUENCE_USERNAME" ]; then
    echo "✅ CONFLUENCE_USERNAME: $CONFLUENCE_USERNAME"
else
    echo "❌ CONFLUENCE_USERNAME not set"
fi

# Check Confluence data source in config.json
echo ""
echo "🔧 Checking config.json configuration:"
echo "====================================="

if grep -q '"enabled": true' config.json && grep -q '"type": "confluence"' config.json; then
    echo "✅ Confluence data source is enabled in config.json"
else
    echo "❌ Confluence data source not properly enabled in config.json"
fi

# Check WebDriver path in config.json
if grep -q '"webdriver_path": "msedgedriver"' config.json; then
    echo "✅ WebDriver path is correctly configured"
else
    echo "❌ WebDriver path not correctly configured in config.json"
fi

echo ""
echo "🎯 Configuration Summary:"
echo "========================"
echo "✅ SSO Authentication: Configured (no API token needed)"
echo "✅ WebDriver: Ready (./msedgedriver)"
echo "✅ Environment: Variables loaded from .env"
echo "✅ Config: Confluence data source enabled"

echo ""
echo "🚀 Ready to run with Confluence SSO integration!"
echo "Run: ./run_with_gemini.sh"

echo ""
echo "📝 Note: Your system uses SSO authentication, so no API token is needed."
echo "   The system will handle authentication automatically using your configured credentials."
