#!/bin/bash

# Load environment variables from .env file if it exists
if [ -f .env ]; then
    echo "📋 Loading environment variables from .env file..."
    set -a  # automatically export all variables
    source .env
    set +a  # stop automatically exporting
fi

# Ensure we're using OpenRouter
echo "🚀 Setting up OpenRouter with free model..."

export LLM_PROVIDER=openrouter
export OPENROUTER_MODEL="deepseek/deepseek-chat-v3.1:free"
# Alternative models: qwen/qwen3-coder:free, meta-llama/llama-3.1-405b-instruct:free
export LLM_TEMPERATURE=0.7
export LLM_MAX_TOKENS=32768

# Check for OpenRouter API key
if [ -z "$OPENROUTER_API_KEY" ]; then
    echo "❌ OPENROUTER_API_KEY environment variable not set"
    echo "💡 Please get your API key from: https://openrouter.ai/keys"
    echo "💡 Then set it with: export OPENROUTER_API_KEY=your_api_key_here"
    echo "💡 Or add it to your .env file: OPENROUTER_API_KEY=your_api_key_here"
    exit 1
fi

echo "✅ Configuration set:"
echo "  Provider: $LLM_PROVIDER" 
echo "  Model: $OPENROUTER_MODEL"
echo "  Temperature: $LLM_TEMPERATURE"
echo "  Max Tokens: $LLM_MAX_TOKENS"
if [ ${#OPENROUTER_API_KEY} -ge 4 ]; then
    echo "  API Key: ***${OPENROUTER_API_KEY: -4}"
else
    echo "  API Key: ***"
fi

echo ""
echo "🔥 Running multi-agent system with OpenRouter + DeepSeek..."

# Run with PDF format
echo "Generating PDF document..."
if python main.py run --config config.json --format "pdf" --workflow "balanced"; then
    echo ""
    echo "✅ Document generation completed successfully!"
else
    echo ""
    echo "❌ Document generation failed. Please check the error messages above."
    exit 1
fi