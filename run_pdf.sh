#!/bin/bash

# Generate PDF document using Gemini with optimal settings
echo "🚀 Generating PDF document with Gemini..."

# Set Gemini configuration
export LLM_PROVIDER=gemini
export GEMINI_API_KEY="${GEMINI_API_KEY:?Set GEMINI_API_KEY in your environment}"
export GEMINI_MODEL=gemini-1.5-flash-latest
export LLM_TEMPERATURE=0.3
export LLM_MAX_TOKENS=32768

echo "✅ Configuration set:"
echo "  Provider: $LLM_PROVIDER"
echo "  Model: $GEMINI_MODEL"
echo "  Temperature: $LLM_TEMPERATURE"
echo "  Max Tokens: $LLM_MAX_TOKENS"
echo "  Output Format: PDF"
echo ""

# Install PDF dependencies if not already installed
echo "📦 Installing PDF generation dependencies..."
pip install weasyprint markdown reportlab markdown-pdf

echo ""
echo "🔥 Generating PDF document..."
python main.py run --config config.json --format pdf --output output

echo ""
echo "✅ PDF generation completed!"
echo "📄 Check the output directory for your PDF file"
