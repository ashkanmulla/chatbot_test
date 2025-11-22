"""
SQLAlchemy database models
Store metadata about Excel files, metrics, query plans, and insights
"""
from sqlalchemy import Column, Integer, String, Text, JSON, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.connection import Base


class ExcelFile(Base):
    """
    Catalog of ingested Excel files
    """
    __tablename__ = "excel_files"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    file_size_mb = Column(Float)
    upload_date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Profiling metadata
    num_sheets = Column(Integer)
    total_rows = Column(Integer)
    total_columns = Column(Integer)
    schema_fingerprint = Column(String(64))  # Hash of structure
    
    # Processing status
    is_processed = Column(Boolean, default=False)
    processing_error = Column(Text, nullable=True)
    
    # Metadata as JSON
    metadata = Column(JSON, nullable=True)
    
    # TODO: Add relationships to sheets, canonical tables


class MetricDefinition(Base):
    """
    Semantic layer: Business metrics and their definitions
    """
    __tablename__ = "metric_definitions"
    
    id = Column(Integer, primary_key=True, index=True)
    metric_name = Column(String(200), unique=True, nullable=False, index=True)
    
    # Natural language
    description = Column(Text, nullable=False)
    aliases = Column(JSON, nullable=True)  # List of alternative names
    
    # SQL query template
    sql_template = Column(Text, nullable=False)
    
    # Metadata
    category = Column(String(100))  # e.g., "Sales", "Finance", "Operations"
    unit = Column(String(50))  # e.g., "USD", "units", "percentage"
    aggregation = Column(String(50))  # e.g., "sum", "avg", "count"
    
    # Dependencies
    depends_on_tables = Column(JSON, nullable=True)  # List of table names
    depends_on_metrics = Column(JSON, nullable=True)  # List of other metrics
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # TODO: Add relationships to query plans


class QueryPlan(Base):
    """
    Generated SQL query plans for CEO questions
    """
    __tablename__ = "query_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Question
    question = Column(Text, nullable=False)
    intent = Column(String(200))  # Classified intent
    
    # Identified metrics
    metrics = Column(JSON, nullable=True)  # List of metric IDs or names
    
    # Generated SQL
    sql_query = Column(Text, nullable=False)
    
    # Execution
    execution_time_ms = Column(Float, nullable=True)
    result_count = Column(Integer, nullable=True)
    error = Column(Text, nullable=True)
    
    # Session tracking
    session_id = Column(String(100), index=True)
    user_id = Column(String(100), index=True, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ProactiveInsight(Base):
    """
    Generated proactive insights for CEO dashboard
    """
    __tablename__ = "proactive_insights"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Insight content
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100))  # e.g., "risk", "opportunity", "trend"
    
    # Supporting data
    metric_value = Column(Float, nullable=True)
    metric_change_pct = Column(Float, nullable=True)
    confidence_score = Column(Float, nullable=True)  # 0.0 to 1.0
    
    # Recommendation
    recommended_action = Column(Text, nullable=True)
    
    # Metadata
    data_sources = Column(JSON, nullable=True)  # List of tables/files used
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)
    
    # Display priority (1 = highest)
    priority = Column(Integer, default=5)
    
    # TODO: Add user_id for multi-user support


# TODO: Add more models as needed:
# - ExcelSheet (individual sheets within files)
# - CanonicalTable (normalized data)
# - SessionMemory (conversation history)
# - RagDocument (embedded documents)
