"""
LLM Service - Multi-provider LLM integration
Supports OpenAI, Anthropic, HuggingFace, and Ollama (local).
"""

import logging
import requests
from typing import Dict, Optional
from abc import ABC, abstractmethod

from backend.config import get_config

logger = logging.getLogger(__name__)
config = get_config()


class LLMProvider(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate text from prompt"""
        pass


class HuggingFaceLLM(LLMProvider):
    """HuggingFace Inference API provider"""
    
    def __init__(self, api_token: str, model: str, api_url: str):
        self.api_token = api_token
        self.model = model
        self.api_url = api_url
        self.headers = {"Authorization": f"Bearer {api_token}"} if api_token else {}
    
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate text using HuggingFace API"""
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": kwargs.get('max_tokens', config.MAX_TOKENS),
                "temperature": kwargs.get('temperature', config.TEMPERATURE),
                "top_p": kwargs.get('top_p', config.TOP_P),
                "do_sample": True
            }
        }
        
        try:
            response = requests.post(self.api_url, headers=self.headers, json=payload, timeout=30)
            
            if response.status_code != 200:
                logger.error(f"HuggingFace API error: {response.status_code} - {response.text}")
                return f"Error: Could not generate response (Status: {response.status_code})"
            
            result = response.json()
            
            # Handle different response formats
            if isinstance(result, list) and len(result) > 0:
                if "generated_text" in result[0]:
                    return result[0]["generated_text"].strip()
            elif isinstance(result, dict) and "generated_text" in result:
                return result["generated_text"].strip()
            
            logger.warning(f"Unexpected HuggingFace response format: {result}")
            return str(result)
            
        except requests.exceptions.Timeout:
            logger.error("HuggingFace API timeout")
            return "Error: Request timed out. The model may be loading, please try again."
        except Exception as e:
            logger.error(f"HuggingFace API exception: {e}")
            return f"Error: {str(e)}"


class OpenAILLM(LLMProvider):
    """OpenAI API provider"""
    
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model
        self.api_url = "https://api.openai.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate text using OpenAI API"""
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": kwargs.get('max_tokens', config.MAX_TOKENS),
            "temperature": kwargs.get('temperature', config.TEMPERATURE),
            "top_p": kwargs.get('top_p', config.TOP_P),
        }
        
        try:
            response = requests.post(self.api_url, headers=self.headers, json=payload, timeout=30)
            
            if response.status_code != 200:
                logger.error(f"OpenAI API error: {response.status_code} - {response.text}")
                return f"Error: Could not generate response (Status: {response.status_code})"
            
            result = response.json()
            return result["choices"][0]["message"]["content"].strip()
            
        except Exception as e:
            logger.error(f"OpenAI API exception: {e}")
            return f"Error: {str(e)}"


class OllamaLLM(LLMProvider):
    """Ollama local LLM provider"""
    
    def __init__(self, base_url: str, model: str):
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.api_url = f"{self.base_url}/api/generate"
    
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate text using Ollama local API"""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": kwargs.get('temperature', config.TEMPERATURE),
                "top_p": kwargs.get('top_p', config.TOP_P),
                "num_predict": kwargs.get('max_tokens', config.MAX_TOKENS),
            }
        }
        
        try:
            response = requests.post(self.api_url, json=payload, timeout=60)
            
            if response.status_code != 200:
                logger.error(f"Ollama API error: {response.status_code} - {response.text}")
                return f"Error: Could not generate response (Status: {response.status_code})"
            
            result = response.json()
            return result.get("response", "").strip()
            
        except requests.exceptions.ConnectionError:
            logger.error(f"Could not connect to Ollama at {self.base_url}")
            return "Error: Could not connect to local Ollama server. Make sure it's running."
        except Exception as e:
            logger.error(f"Ollama API exception: {e}")
            return f"Error: {str(e)}"


class FallbackLLM(LLMProvider):
    """Fallback provider when no LLM is available"""
    
    def generate(self, prompt: str, **kwargs) -> str:
        """Return a message indicating LLM is unavailable"""
        return (
            "LLM service is currently unavailable. Here are the relevant sources "
            "found for your query. Please visit the links for detailed information."
        )


class LLMService:
    """
    LLM Service that manages different LLM providers.
    Automatically selects and initializes the appropriate provider.
    """
    
    def __init__(self):
        self.provider = self._initialize_provider()
        self.provider_name = config.LLM_PROVIDER
    
    def _initialize_provider(self) -> LLMProvider:
        """Initialize the appropriate LLM provider based on configuration"""
        provider_name = config.LLM_PROVIDER.lower()
        llm_config = config.get_llm_config()
        
        try:
            if provider_name == 'openai':
                api_key = llm_config.get('api_key')
                if not api_key:
                    logger.warning("OpenAI API key not found, using fallback")
                    return FallbackLLM()
                return OpenAILLM(api_key, llm_config['model'])
            
            elif provider_name == 'huggingface':
                api_token = llm_config.get('api_token')
                if not api_token:
                    logger.warning("HuggingFace API token not found, using fallback")
                    return FallbackLLM()
                return HuggingFaceLLM(
                    api_token,
                    llm_config['model'],
                    llm_config['api_url']
                )
            
            elif provider_name == 'ollama':
                return OllamaLLM(llm_config['base_url'], llm_config['model'])
            
            else:
                logger.warning(f"Unknown LLM provider: {provider_name}, using fallback")
                return FallbackLLM()
                
        except Exception as e:
            logger.error(f"Failed to initialize LLM provider: {e}")
            return FallbackLLM()
    
    def generate(self, prompt: str, **kwargs) -> str:
        """
        Generate text using the configured LLM provider.
        
        Args:
            prompt: The prompt to send to the LLM
            **kwargs: Additional generation parameters
            
        Returns:
            Generated text response
        """
        logger.info(f"Generating response using {self.provider_name}")
        return self.provider.generate(prompt, **kwargs)
    
    def is_available(self) -> bool:
        """Check if LLM is available (not fallback)"""
        return not isinstance(self.provider, FallbackLLM)


# Global instance
_llm_service = None


def get_llm_service() -> LLMService:
    """Get or create the global LLM service instance"""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service

