"""
Configuration management using Pydantic Settings
All environment variables are loaded from .env file
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    """
    
    # App metadata
    APP_NAME: str = "CEO Analytics Chatbot Backend"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:5000", "http://localhost:3000"]
    
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/ceo_analytics"
    USE_DUCKDB: bool = False  # Toggle between PostgreSQL and DuckDB
    DUCKDB_PATH: str = "./data/analytics.duckdb"
    
    # Vector Store
    VECTOR_STORE_TYPE: str = "chroma"  # Options: "chroma" or "pgvector"
    CHROMA_PERSIST_DIR: str = "./data/chroma"
    
    # Ollama Configuration
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_REASONING_MODEL: str = "deepseek-r1:8b"  # Options: deepseek-r1:8b, llama3.1:8b, qwen2:7b, mistral:7b
    OLLAMA_SQL_MODEL: str = "sqlcoder"
    OLLAMA_EMBEDDING_MODEL: str = "mxbai-embed-large"
    
    # OpenAI Configuration (for GPT models)
    OPENAI_API_KEY: Optional[str] = None  # Set via environment variable
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    
    # Model options (for frontend dropdown)
    AVAILABLE_MODELS: List[str] = [
        # Ollama Models (Local)
        "llama3.2:3b",       # Meta's latest small model
        "llama3.1:8b",       # State-of-the-art from Meta
        "mistral:7b",        # High-performing general model
        "qwen2:7b",          # Qwen 2 - General purpose model
        "phi3:3.8b",         # Microsoft Phi-3
        "deepseek-r1:8b",    # DeepSeek R1 for reasoning
        # OpenAI Models (GPT OSS)
        "gpt-4o",            # GPT-4o - Most capable
        "gpt-4o-mini"        # GPT-4o Mini - Faster, cheaper
    ]
    
    # LLM Parameters
    LLM_TEMPERATURE: float = 0.1  # Low for factual responses
    LLM_MAX_TOKENS: int = 4096
    LLM_TIMEOUT: int = 120  # seconds
    
    # RAG Configuration
    RAG_TOP_K: int = 5  # Number of relevant docs to retrieve
    RAG_SIMILARITY_THRESHOLD: float = 0.7
    
    # Session Memory
    SESSION_MEMORY_WINDOW: int = 10  # Last N messages to keep in context
    
    # Excel Ingestion
    EXCEL_UPLOAD_DIR: str = "./data/uploads/excel"
    BASE_DATA_PATH: str = "./data/base_data"  # Base folder for Excel files to scan
    MAX_EXCEL_FILE_SIZE_MB: int = 100
    
    # Insights
    PROACTIVE_INSIGHTS_COUNT: int = 6
    INSIGHT_REFRESH_INTERVAL_HOURS: int = 24
    
    # Web Search
    ENABLE_WEB_SEARCH: bool = False  # Toggle web search feature
    
    # Security
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()
