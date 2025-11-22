"""
Ollama Client
Wrapper for Ollama API interactions
"""
import requests
from typing import Dict, List, AsyncIterator
import json

from app.config import settings


class OllamaClient:
    """
    Client for interacting with Ollama API
    """
    
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.reasoning_model = settings.OLLAMA_REASONING_MODEL
        self.sql_model = settings.OLLAMA_SQL_MODEL
        self.embedding_model = settings.OLLAMA_EMBEDDING_MODEL
    
    def generate(
        self,
        model: str,
        prompt: str,
        system: str = None,
        temperature: float = None,
        stream: bool = False
    ) -> str | AsyncIterator[str]:
        """
        Generate completion from Ollama
        
        Args:
            model: Model name (or use presets like self.reasoning_model)
            prompt: User prompt
            system: System prompt (optional)
            temperature: Temperature for generation
            stream: Return streaming response
        
        Returns:
            Generated text or streaming iterator
        
        TODO: Implement Ollama API call
        TODO: Handle streaming responses
        TODO: Add error handling and retries
        """
        raise NotImplementedError("TODO: Implement Ollama generation")
    
    def embed(self, text: str) -> List[float]:
        """
        Generate embeddings using Ollama
        
        TODO: Implement embedding generation
        TODO: Cache embeddings for common phrases
        """
        raise NotImplementedError("TODO: Implement embedding generation")
    
    def check_health(self) -> bool:
        """
        Check if Ollama is available
        
        TODO: Implement health check
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
