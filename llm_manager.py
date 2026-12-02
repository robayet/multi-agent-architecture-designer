"""
LLM Manager - Handles different LLM providers (Gemini, Ollama)
"""
import os
import requests
import json
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from enum import Enum
import logging

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not available, rely on system environment
import os
import requests
import json
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from enum import Enum
import logging

class LLMProvider(Enum):
    GEMINI = "gemini"
    OLLAMA = "ollama"
    OPENROUTER = "openrouter"

@dataclass
class LLMConfig:
    """Configuration for LLM providers"""
    provider: LLMProvider
    model_name: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 4096

class LLMManager:
    """Manages different LLM providers"""
    
    def __init__(self, config: LLMConfig):
        self.config = config
        self.logger = logging.getLogger("LLMManager")
        self._setup_provider()
    
    def _setup_provider(self):
        """Setup the LLM provider based on configuration"""
        if self.config.provider == LLMProvider.GEMINI:
            self._setup_gemini()
        elif self.config.provider == LLMProvider.OLLAMA:
            self._setup_ollama()
        elif self.config.provider == LLMProvider.OPENROUTER:
            self._setup_openrouter()
        else:
            raise ValueError(f"Unsupported LLM provider: {self.config.provider}")
    
    def _setup_gemini(self):
        """Setup Google Gemini"""
        try:
            import google.generativeai as genai
            if self.config.api_key:
                genai.configure(api_key=self.config.api_key)
                self.model = genai.GenerativeModel(self.config.model_name)
                self.logger.info(f"Initialized Gemini with model: {self.config.model_name}")
            else:
                raise ValueError("Gemini API key not provided")
        except ImportError:
            raise ImportError("google-generativeai not installed. Install with: pip install google-generativeai")
    
    def _setup_ollama(self):
        """Setup Ollama"""
        self.base_url = self.config.base_url or "http://localhost:11434"
        self.logger.info(f"Initialized Ollama with base URL: {self.base_url}, model: {self.config.model_name}")
        
        # Test Ollama connection
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                available_models = [model['name'] for model in response.json().get('models', [])]
                if self.config.model_name not in available_models:
                    self.logger.warning(f"Model {self.config.model_name} not found. Available models: {available_models}")
                    # Suggest pulling the model
                    self.logger.info(f"To pull the model, run: ollama pull {self.config.model_name}")
            else:
                self.logger.warning("Could not connect to Ollama. Make sure Ollama is running.")
        except requests.exceptions.RequestException as e:
            self.logger.warning(f"Could not test Ollama connection: {e}")
    
    def _setup_openrouter(self):
        """Setup OpenRouter"""
        if not self.config.api_key:
            raise ValueError("OpenRouter API key is required")
        
        self.base_url = self.config.base_url or "https://openrouter.ai/api/v1"
        self.logger.info(f"Initialized OpenRouter with model: {self.config.model_name}")
        
        # Test OpenRouter connection
        try:
            headers = {
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json"
            }
            # Simple test to check API key validity
            test_payload = {
                "model": self.config.model_name,
                "messages": [{"role": "user", "content": "Hi"}],
                "max_tokens": 1
            }
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=test_payload,
                timeout=10
            )
            if response.status_code == 200:
                self.logger.info("OpenRouter connection test successful")
            else:
                self.logger.warning(f"OpenRouter test returned status {response.status_code}")
        except Exception as e:
            self.logger.warning(f"Could not test OpenRouter connection: {e}")
    
    def generate_response(self, prompt: str, context: str = "") -> str:
        """Generate response using the configured LLM provider"""
        full_prompt = f"{context}\n\n{prompt}" if context else prompt
        
        if self.config.provider == LLMProvider.GEMINI:
            return self._generate_gemini_response(full_prompt)
        elif self.config.provider == LLMProvider.OLLAMA:
            return self._generate_ollama_response(full_prompt)
        elif self.config.provider == LLMProvider.OPENROUTER:
            return self._generate_openrouter_response(full_prompt)
        else:
            raise ValueError(f"Unsupported provider: {self.config.provider}")
    
    def _generate_gemini_response(self, prompt: str) -> str:
        """Generate response using Gemini"""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            self.logger.error(f"Error generating Gemini response: {e}")
            raise
    
    def _generate_ollama_response(self, prompt: str) -> str:
        """Generate response using Ollama"""
        try:
            payload = {
                "model": self.config.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": self.config.temperature,
                    "num_predict": self.config.max_tokens
                }
            }
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=120  # Increased timeout for local models
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '')
            else:
                error_msg = f"Ollama API error: {response.status_code} - {response.text}"
                self.logger.error(error_msg)
                raise Exception(error_msg)
                
        except requests.exceptions.RequestException as e:
            error_msg = f"Error connecting to Ollama: {e}"
            self.logger.error(error_msg)
            raise Exception(error_msg)
    
    def _generate_openrouter_response(self, prompt: str) -> str:
        """Generate response using OpenRouter"""
        try:
            headers = {
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/multi-agent-llm",
                "X-Title": "Multi-Agent LLM System"
            }
            
            payload = {
                "model": self.config.model_name,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": self.config.max_tokens or 4000,
                "temperature": self.config.temperature or 0.7
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                error_msg = f"OpenRouter API error: {response.status_code} - {response.text}"
                self.logger.error(error_msg)
                raise Exception(error_msg)
                
        except requests.exceptions.RequestException as e:
            error_msg = f"Error connecting to OpenRouter: {e}"
            self.logger.error(error_msg)
            raise Exception(error_msg)
    
    def chat_completion(self, messages: List[Dict[str, str]]) -> str:
        """Generate response using chat completion format"""
        if self.config.provider == LLMProvider.OLLAMA:
            # Convert messages to single prompt for Ollama
            prompt_parts = []
            for message in messages:
                role = message.get('role', 'user')
                content = message.get('content', '')
                if role == 'system':
                    prompt_parts.append(f"System: {content}")
                elif role == 'user':
                    prompt_parts.append(f"User: {content}")
                elif role == 'assistant':
                    prompt_parts.append(f"Assistant: {content}")
            
            prompt = "\n".join(prompt_parts)
            return self._generate_ollama_response(prompt)
        
        elif self.config.provider == LLMProvider.GEMINI:
            # For Gemini, combine messages into single prompt
            prompt = "\n".join([f"{msg.get('role', 'user')}: {msg.get('content', '')}" for msg in messages])
            return self._generate_gemini_response(prompt)
        
        elif self.config.provider == LLMProvider.OPENROUTER:
            # OpenRouter supports chat completion format directly
            try:
                headers = {
                    "Authorization": f"Bearer {self.config.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://github.com/multi-agent-llm",
                    "X-Title": "Multi-Agent LLM System"
                }
                
                payload = {
                    "model": self.config.model_name,
                    "messages": messages,
                    "max_tokens": self.config.max_tokens or 4000,
                    "temperature": self.config.temperature or 0.7
                }
                
                response = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=120
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result['choices'][0]['message']['content']
                else:
                    error_msg = f"OpenRouter API error: {response.status_code} - {response.text}"
                    self.logger.error(error_msg)
                    raise Exception(error_msg)
                    
            except requests.exceptions.RequestException as e:
                error_msg = f"Error connecting to OpenRouter: {e}"
                self.logger.error(error_msg)
                raise Exception(error_msg)
        
        else:
            raise ValueError(f"Unsupported provider for chat completion: {self.config.provider}")
    
    def is_available(self) -> bool:
        """Check if the LLM provider is available"""
        if self.config.provider == LLMProvider.GEMINI:
            return hasattr(self, 'model') and self.model is not None
        elif self.config.provider == LLMProvider.OLLAMA:
            try:
                response = requests.get(f"{self.base_url}/api/tags", timeout=5)
                return response.status_code == 200
            except:
                return False
        elif self.config.provider == LLMProvider.OPENROUTER:
            try:
                headers = {"Authorization": f"Bearer {self.config.api_key}"}
                response = requests.get("https://openrouter.ai/api/v1/models", headers=headers, timeout=5)
                return response.status_code == 200
            except:
                return False
        return False

def create_llm_from_env() -> LLMManager:
    """Create LLM manager from environment variables"""
    provider_str = os.getenv('LLM_PROVIDER', 'ollama').lower()
    
    try:
        provider = LLMProvider(provider_str)
    except ValueError:
        provider = LLMProvider.OLLAMA  # Default to Ollama
    
    # Load config.json for default values
    config_data = {}
    try:
        with open('config.json', 'r') as f:
            config_data = json.load(f)
    except Exception:
        pass
    
    llm_config = config_data.get('llm_configuration', {})
    default_max_tokens = llm_config.get('default_max_tokens', 32768)
    default_temperature = llm_config.get('default_temperature', 0.5)
    
    if provider == LLMProvider.GEMINI:
        gemini_config = llm_config.get('providers', {}).get('gemini', {})
        config = LLMConfig(
            provider=provider,
            model_name=os.getenv('GEMINI_MODEL', gemini_config.get('model', 'gemini-1.5-flash-latest')),
            api_key=os.getenv('GEMINI_API_KEY'),
            temperature=float(os.getenv('LLM_TEMPERATURE', str(gemini_config.get('temperature', default_temperature)))),
            max_tokens=int(os.getenv('LLM_MAX_TOKENS', str(gemini_config.get('max_tokens', default_max_tokens))))
        )
    elif provider == LLMProvider.OPENROUTER:
        openrouter_config = llm_config.get('providers', {}).get('openrouter', {})
        config = LLMConfig(
            provider=provider,
            model_name=os.getenv('OPENROUTER_MODEL', openrouter_config.get('model', 'meta-llama/llama-3.1-405b-instruct:free')),
            api_key=os.getenv('OPENROUTER_API_KEY'),
            base_url=os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1'),
            temperature=float(os.getenv('LLM_TEMPERATURE', str(openrouter_config.get('temperature', default_temperature)))),
            max_tokens=int(os.getenv('LLM_MAX_TOKENS', str(openrouter_config.get('max_tokens', default_max_tokens))))
        )
    else:  # Ollama
        ollama_config = llm_config.get('providers', {}).get('ollama', {})
        config = LLMConfig(
            provider=provider,
            model_name=os.getenv('OLLAMA_MODEL', ollama_config.get('model', 'llama3.1:latest')),
            base_url=os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434'),
            temperature=float(os.getenv('LLM_TEMPERATURE', str(ollama_config.get('temperature', default_temperature)))),
            max_tokens=int(os.getenv('LLM_MAX_TOKENS', str(ollama_config.get('max_tokens', 8192))))
        )
    
    return LLMManager(config)
