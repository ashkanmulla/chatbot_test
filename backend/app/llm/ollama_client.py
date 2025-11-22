"""
Ollama Client with LangChain Integration
Provides LLM instances for reasoning, SQL generation, and embeddings
"""
from langchain_community.llms import Ollama
from langchain_community.embeddings import OllamaEmbeddings
from langchain_core.language_models import BaseLLM
from langchain_core.embeddings import Embeddings
from typing import List
import requests

from app.config import settings


class OllamaClientManager:
    """
    Manager for Ollama LLM instances
    
    Provides singleton access to:
    - Reasoning LLM (for general question answering)
    - SQL LLM (for SQL generation)
    - Embedding model (for RAG)
    """
    
    _reasoning_llm: BaseLLM = None
    _sql_llm: BaseLLM = None
    _embedding_model: Embeddings = None
    
    @classmethod
    def get_reasoning_llm(cls, retry_count: int = 3) -> BaseLLM:
        """
        Get LangChain Ollama instance for main reasoning
        
        Model: deepseek-r1:8b or llama3.1:8b
        Use: General question answering, intent parsing, final answer generation
        
        Returns:
            LangChain Ollama LLM instance
        
        Raises:
            RuntimeError: If model not available after retries
        """
        if cls._reasoning_llm is None:
            # Check health first
            if not cls.check_health():
                raise RuntimeError(
                    f"Ollama not available or model {settings.OLLAMA_REASONING_MODEL} not loaded. "
                    f"Run: ollama pull {settings.OLLAMA_REASONING_MODEL}"
                )
            
            cls._reasoning_llm = Ollama(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_REASONING_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                num_ctx=settings.LLM_MAX_TOKENS,
                timeout=settings.LLM_TIMEOUT
            )
        return cls._reasoning_llm
    
    @classmethod
    def get_sql_llm(cls) -> BaseLLM:
        """
        Get LangChain Ollama instance for SQL generation
        
        Model: sqlcoder or duckdb-nsql
        Use: Generate SQL queries from natural language + schema
        
        Returns:
            LangChain Ollama LLM instance
        """
        if cls._sql_llm is None:
            cls._sql_llm = Ollama(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_SQL_MODEL,
                temperature=0.0,  # Low temperature for deterministic SQL
                num_ctx=4096,     # Enough for schema + query
                timeout=settings.LLM_TIMEOUT
            )
        return cls._sql_llm
    
    @classmethod
    def get_embedding_model(cls) -> Embeddings:
        """
        Get LangChain Ollama embeddings for RAG
        
        Model: mxbai-embed-large or nomic-embed-text
        Use: Document embeddings for semantic search
        
        Returns:
            LangChain OllamaEmbeddings instance
        """
        if cls._embedding_model is None:
            cls._embedding_model = OllamaEmbeddings(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_EMBEDDING_MODEL
            )
        return cls._embedding_model
    
    @classmethod
    def check_health(cls) -> bool:
        """
        Check if Ollama is available and models are loaded
        
        Returns:
            True if healthy, False otherwise
        """
        try:
            response = requests.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=5)
            if response.status_code == 200:
                # Check if required models are available
                data = response.json()
                models = [model['name'] for model in data.get('models', [])]
                
                # Check for reasoning model
                reasoning_available = any(
                    settings.OLLAMA_REASONING_MODEL in model 
                    for model in models
                )
                
                # Check for SQL model
                sql_available = any(
                    settings.OLLAMA_SQL_MODEL in model 
                    for model in models
                )
                
                # Check for embedding model
                embedding_available = any(
                    settings.OLLAMA_EMBEDDING_MODEL in model 
                    for model in models
                )
                
                if not reasoning_available:
                    print(f"⚠️  Reasoning model {settings.OLLAMA_REASONING_MODEL} not found")
                if not sql_available:
                    print(f"⚠️  SQL model {settings.OLLAMA_SQL_MODEL} not found")
                if not embedding_available:
                    print(f"⚠️  Embedding model {settings.OLLAMA_EMBEDDING_MODEL} not found")
                
                return reasoning_available and sql_available and embedding_available
            return False
        except Exception as e:
            print(f"❌ Ollama health check failed: {str(e)}")
            return False


# Convenience functions for direct access
def get_reasoning_llm() -> BaseLLM:
    """Get reasoning LLM instance"""
    return OllamaClientManager.get_reasoning_llm()


def get_sql_llm() -> BaseLLM:
    """Get SQL LLM instance"""
    return OllamaClientManager.get_sql_llm()


def get_embedding_model() -> Embeddings:
    """Get embedding model instance"""
    return OllamaClientManager.get_embedding_model()
