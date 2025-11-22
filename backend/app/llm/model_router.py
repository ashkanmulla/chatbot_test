"""
Model Router
Routes between OpenAI (GPT) and Ollama models
"""
import os
from typing import Optional, Iterator
from app.config import settings
from app.llm.ollama_client import OllamaClient
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    OpenAI = None


class ModelRouter:
    """
    Routes LLM requests to appropriate backend (OpenAI or Ollama)
    
    Usage:
        router = ModelRouter()
        response = router.generate(
            model="gpt-4o",  # or "qwen2:7b"
            prompt="What is AI?",
            stream=False
        )
    """
    
    def __init__(self):
        """Initialize router with OpenAI and Ollama clients"""
        # Initialize Ollama client
        self.ollama = OllamaClient(
            base_url=settings.OLLAMA_BASE_URL,
            default_model=settings.OLLAMA_REASONING_MODEL
        )
        
        # Initialize OpenAI client (if API key available)
        self.openai_client = None
        if OPENAI_AVAILABLE and settings.OPENAI_API_KEY:
            self.openai_client = OpenAI(
                api_key=settings.OPENAI_API_KEY,
                base_url=settings.OPENAI_BASE_URL
            )
    
    def is_gpt_model(self, model: str) -> bool:
        """Check if model is a GPT model"""
        return model.startswith("gpt-")
    
    def is_available(self, model: str) -> bool:
        """Check if model is available"""
        if self.is_gpt_model(model):
            return self.openai_client is not None
        else:
            return True  # Assume Ollama models are available
    
    def generate(
        self,
        model: str,
        prompt: str,
        temperature: float = 0.1,
        max_tokens: int = 4096,
        stream: bool = False
    ) -> str | Iterator[str]:
        """
        Generate text using specified model
        
        Args:
            model: Model name (e.g., "gpt-4o", "qwen2:7b")
            prompt: Input prompt
            temperature: Temperature (0.0-1.0)
            max_tokens: Maximum tokens
            stream: Whether to stream response
        
        Returns:
            Generated text (str) or stream iterator
        """
        if self.is_gpt_model(model):
            return self._generate_openai(model, prompt, temperature, max_tokens, stream)
        else:
            return self._generate_ollama(model, prompt, temperature, max_tokens, stream)
    
    def _generate_openai(
        self,
        model: str,
        prompt: str,
        temperature: float,
        max_tokens: int,
        stream: bool
    ) -> str | Iterator[str]:
        """Generate using OpenAI API"""
        if not self.openai_client:
            raise ValueError("OpenAI API key not configured. Set OPENAI_API_KEY environment variable.")
        
        response = self.openai_client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream
        )
        
        if stream:
            def stream_generator():
                for chunk in response:
                    if chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content
            return stream_generator()
        else:
            return response.choices[0].message.content
    
    def _generate_ollama(
        self,
        model: str,
        prompt: str,
        temperature: float,
        max_tokens: int,
        stream: bool
    ) -> str | Iterator[str]:
        """Generate using Ollama"""
        if stream:
            return self.ollama.generate_stream(
                model=model,
                prompt=prompt,
                temperature=temperature,
                max_tokens=max_tokens
            )
        else:
            return self.ollama.generate(
                model=model,
                prompt=prompt,
                temperature=temperature,
                max_tokens=max_tokens
            )
    
    def chat(
        self,
        model: str,
        messages: list,
        temperature: float = 0.1,
        max_tokens: int = 4096,
        stream: bool = False
    ) -> str | Iterator[str]:
        """
        Chat completion using specified model
        
        Args:
            model: Model name
            messages: List of message dicts [{"role": "user", "content": "..."}]
            temperature: Temperature
            max_tokens: Maximum tokens
            stream: Whether to stream
        
        Returns:
            Generated response (str) or stream iterator
        """
        if self.is_gpt_model(model):
            return self._chat_openai(model, messages, temperature, max_tokens, stream)
        else:
            return self._chat_ollama(model, messages, temperature, max_tokens, stream)
    
    def _chat_openai(
        self,
        model: str,
        messages: list,
        temperature: float,
        max_tokens: int,
        stream: bool
    ) -> str | Iterator[str]:
        """Chat using OpenAI API"""
        if not self.openai_client:
            raise ValueError("OpenAI API key not configured.")
        
        response = self.openai_client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream
        )
        
        if stream:
            def stream_generator():
                for chunk in response:
                    if chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content
            return stream_generator()
        else:
            return response.choices[0].message.content
    
    def _chat_ollama(
        self,
        model: str,
        messages: list,
        temperature: float,
        max_tokens: int,
        stream: bool
    ) -> str | Iterator[str]:
        """Chat using Ollama"""
        # Convert messages to Ollama format
        if stream:
            return self.ollama.chat_stream(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
        else:
            return self.ollama.chat(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )


# Global router instance
_router = None

def get_model_router() -> ModelRouter:
    """Get or create global ModelRouter instance"""
    global _router
    if _router is None:
        _router = ModelRouter()
    return _router
