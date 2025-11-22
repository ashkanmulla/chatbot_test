"""
FastAPI Backend for CEO Analytics Chatbot
Main application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from app.config import settings
from app.api import chat_routes, insight_routes, admin_routes, voice_routes, proactive_routes


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle manager for the application
    """
    # Startup
    print(f"🚀 Starting {settings.APP_NAME}")
    print(f"📊 Database: {settings.DATABASE_URL[:20]}...")
    print(f"🤖 Ollama URL: {settings.OLLAMA_BASE_URL}")
    
    # TODO: Initialize database connection
    # TODO: Initialize vector store (Chroma/PGVector)
    # TODO: Warm up Ollama models
    # TODO: Load metric catalog
    
    yield
    
    # Shutdown
    print("👋 Shutting down gracefully")
    # TODO: Close database connections
    # TODO: Close vector store connections


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring
    """
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.VERSION,
        "ollama_url": settings.OLLAMA_BASE_URL,
    }


@app.get("/")
async def root():
    """
    Root endpoint
    """
    return {
        "message": "CEO Analytics Chatbot API",
        "docs": "/docs",
        "health": "/health"
    }


# Register API routes
app.include_router(chat_routes.router, prefix="/api/chat", tags=["Chat"])
app.include_router(insight_routes.router, prefix="/home", tags=["Home Insights"])
app.include_router(admin_routes.router, prefix="/api/admin", tags=["Admin"])
app.include_router(voice_routes.router)  # Voice transcription
app.include_router(proactive_routes.router)  # Proactive questions


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )
