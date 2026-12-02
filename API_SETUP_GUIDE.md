# API Setup Guide

This guide will help you set up different LLM providers for the Multi-Agent LLM System.

## 🔑 Available Providers

### 1. OpenRouter + DeepSeek (Recommended for Free Usage)

**Advantages:**
- Free tier available with `deepseek/deepseek-chat-v3.1:free`
- High-quality responses
- Good rate limits
- Reliable API

**Setup:**
1. Visit [OpenRouter](https://openrouter.ai/)
2. Create an account
3. Go to [API Keys](https://openrouter.ai/keys)
4. Generate a new API key
5. Set environment variables:

```bash
export OPENROUTER_API_KEY="your_api_key_here"
export LLM_PROVIDER="openrouter"
export OPENROUTER_MODEL="deepseek/deepseek-chat-v3.1:free"
```

**Test the setup:**
```bash
python test_openrouter.py
```

**Run the system:**
```bash
bash run_with_openrouter.sh
```

### 2. Local Ollama

**Advantages:**
- Completely free
- No API limits
- Privacy (runs locally)
- No internet required after model download

**Setup:**
1. Install Ollama from [ollama.ai](https://ollama.ai/)
2. Start Ollama service:
```bash
ollama serve
```
3. Pull a model (recommended):
```bash
ollama pull llama3.2
# or
ollama pull deepseek-r1:8b
# or
ollama pull qwen2.5:latest
```

**Test the setup:**
```bash
python test_ollama.py
```

**Run the system:**
```bash
bash run_with_ollama.sh
```

### 3. Google Gemini

**Advantages:**
- High-quality responses
- Fast API
- Good for complex reasoning

**Limitations:**
- Has daily quotas (50 requests/day on free tier)
- Requires Google account

**Setup:**
1. Visit [Google AI Studio](https://aistudio.google.com/)
2. Generate an API key
3. Set environment variables:

```bash
export GEMINI_API_KEY="your_api_key_here"
export LLM_PROVIDER="gemini"
```

**Run the system:**
```bash
bash run_with_gemini.sh
```

## 🧪 Testing Your Setup

### Quick Tests

1. **Test OpenRouter:**
```bash
python test_openrouter.py
```

2. **Test Ollama:**
```bash
python test_ollama.py
```

### Full System Test

1. **With OpenRouter:**
```bash
# Set your API key first
export OPENROUTER_API_KEY="your_key_here"
bash run_with_openrouter.sh
```

2. **With Ollama:**
```bash
# Make sure Ollama is running and has models
bash run_with_ollama.sh
```

## 🔧 Environment Variables Reference

### OpenRouter
```bash
export LLM_PROVIDER="openrouter"
export OPENROUTER_API_KEY="your_api_key"
export OPENROUTER_MODEL="deepseek/deepseek-chat-v3.1:free"  # or other models
export LLM_TEMPERATURE="0.5"                                # 0.0-1.0
export LLM_MAX_TOKENS="4096"                               # Max response length
```

### Ollama
```bash
export LLM_PROVIDER="ollama"
export OLLAMA_MODEL="llama3.2:latest"                      # or other installed models
export OLLAMA_BASE_URL="http://localhost:11434"            # Default Ollama URL
export LLM_TEMPERATURE="0.5"
export LLM_MAX_TOKENS="4096"
```

### Gemini
```bash
export LLM_PROVIDER="gemini"
export GEMINI_API_KEY="your_api_key"
export GEMINI_MODEL="gemini-1.5-flash-latest"
export LLM_TEMPERATURE="0.5"
export LLM_MAX_TOKENS="4096"
```

## 💡 Tips

1. **For Development/Testing:** Use OpenRouter (free tier) or Ollama (local)
2. **For Production:** Consider paid tiers of cloud providers
3. **For Privacy:** Use Ollama with local models
4. **For Speed:** Gemini or OpenRouter are typically faster than local models

## 🚨 Troubleshooting

### OpenRouter Issues
- **401 Unauthorized:** Check your API key
- **429 Rate Limited:** You've hit the rate limit, wait or upgrade
- **Model not found:** Check the model name is correct

### Ollama Issues
- **Connection refused:** Make sure `ollama serve` is running
- **Model not found:** Pull the model first with `ollama pull model_name`
- **Slow responses:** Large models need more RAM and CPU

### Gemini Issues
- **Quota exceeded:** You've hit the daily limit (50 requests/day free)
- **API key invalid:** Generate a new key from Google AI Studio
