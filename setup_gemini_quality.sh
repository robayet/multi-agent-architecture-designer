#!/bin/bash
# Setup script for optimal LLM configuration for document quality

echo "🚀 Setting up optimal LLM configuration for document quality..."

# Option 1: Use Gemini for highest quality (requires API key)
echo "
📋 OPTION 1: Use Google Gemini (Highest Quality)
============================================
To use Gemini for better document quality, set these environment variables:

export LLM_PROVIDER=gemini
export GEMINI_API_KEY="${GEMINI_API_KEY:?Set GEMINI_API_KEY in your environment}"
export GEMINI_MODEL=gemini-1.5-flash-latest
export LLM_TEMPERATURE=0.3
export LLM_MAX_TOKENS=32768

Then run: python main.py run --config config.json
"

# Option 2: Use DeepSeek for better local quality
echo "
📋 OPTION 2: Use DeepSeek R1 (Better Local Quality)
=================================================
To use DeepSeek R1 for improved reasoning and document quality:

export LLM_PROVIDER=ollama
export OLLAMA_MODEL=deepseek-r1:latest
export LLM_TEMPERATURE=0.3
export LLM_MAX_TOKENS=8192

Then run: python main.py run --config config.json
"

# Option 3: Optimized current setup
echo "
📋 OPTION 3: Optimize Current Llama3.1 Setup
==========================================
To optimize your current llama3.1:8b setup:

export LLM_PROVIDER=ollama
export OLLAMA_MODEL=llama3.1:8b
export LLM_TEMPERATURE=0.3
export LLM_MAX_TOKENS=8192

Then run: python main.py run --config config.json
"

echo "
💡 RECOMMENDATIONS:
- Option 1 (Gemini) provides the highest quality but requires API key
- Option 2 (DeepSeek R1) provides better reasoning for complex documents
- Option 3 (Optimized Llama) improves your current setup with better parameters

🎯 For best document quality, choose Option 1 or 2
📊 Temperature 0.3 = more consistent, less random output

📝 TOKEN LIMITS EXPLAINED:
- Gemini 1.5 Flash: 1M context, 32K output tokens (much higher capability)
- DeepSeek R1: ~32K context, 8K output tokens recommended
- Llama 3.1: ~8K context, 4K-8K output tokens recommended
"
