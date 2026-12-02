"""
Base Agent class for the multi-agent system
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
import logging
import sys
import os

# Add parent directory to path for importing llm_manager
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from llm_manager import LLMManager, create_llm_from_env
    HAS_LLM_MANAGER = True
except ImportError:
    HAS_LLM_MANAGER = False
    # Create a dummy class for type hints when LLM manager is not available
    class LLMManager:
        pass

@dataclass
class AgentResponse:
    """Response structure for agent outputs"""
    agent_name: str
    content: str
    metadata: Dict[str, Any]
    confidence: float
    processing_time: float

class BaseAgent(ABC):
    """Base class for all agents in the system"""
    
    def __init__(self, name: str, llm_manager: Optional[LLMManager] = None):
        self.name = name
        self.logger = logging.getLogger(f"Agent.{name}")
        
        # Use provided LLM manager or create from environment
        if llm_manager:
            self.llm_manager = llm_manager
        elif HAS_LLM_MANAGER:
            try:
                self.llm_manager = create_llm_from_env()
                self.logger.info(f"Initialized with {self.llm_manager.config.provider.value} provider")
            except Exception as e:
                self.logger.error(f"Failed to initialize LLM manager: {e}")
                self.llm_manager = None
        else:
            self.logger.warning("LLM manager not available. Agent will run in mock mode.")
            self.llm_manager = None
    
    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> AgentResponse:
        """Process input data and return agent response"""
        pass
    
    def _generate_response(self, prompt: str, context: str = "") -> str:
        """Generate response using the configured LLM provider"""
        if not self.llm_manager:
            return f"[MOCK RESPONSE] Agent {self.name} would process: {prompt[:100]}..."
        
        try:
            if not self.llm_manager.is_available():
                self.logger.warning(f"LLM provider {self.llm_manager.config.provider.value} not available, using mock response")
                return f"[MOCK RESPONSE] Agent {self.name} would process: {prompt[:100]}..."
            
            return self.llm_manager.generate_response(prompt, context)
        except Exception as e:
            self.logger.error(f"Error generating response: {e}")
            return f"Error: Could not generate response - {str(e)}"
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent"""
        return f"You are {self.name}, a specialized AI agent."
