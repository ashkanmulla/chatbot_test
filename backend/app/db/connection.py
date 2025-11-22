"""
Database connection management
Supports both PostgreSQL and DuckDB based on configuration
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
from typing import Generator

from app.config import settings

# SQLAlchemy Base for models
Base = declarative_base()

# Database engine
if settings.USE_DUCKDB:
    # DuckDB for local development
    engine = create_engine(
        f"duckdb:///{settings.DUCKDB_PATH}",
        echo=settings.DEBUG
    )
else:
    # PostgreSQL for production
    engine = create_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20
    )

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency for FastAPI routes to get database session
    
    Usage:
        @app.get("/items")
        def read_items(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database - create all tables
    TODO: Implement table creation from models
    """
    # TODO: Import all models
    # from app.db.models import ExcelFile, MetricDefinition, QueryPlan, Insight
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized")
