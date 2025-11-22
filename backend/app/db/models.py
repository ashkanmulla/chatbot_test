"""
SQLAlchemy database models
Store metadata about Excel files, metrics, query plans, insights, and canonical data
"""
from sqlalchemy import Column, Integer, String, Text, JSON, DateTime, Float, Boolean, ForeignKey, Numeric, Date, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.connection import Base
import enum


# ============================================================================
# ENUMS
# ============================================================================

class SheetType(str, enum.Enum):
    """Types of Excel sheets detected by profiling"""
    FINANCE_MONTHLY_PIVOT = "FINANCE_MONTHLY_PIVOT"  # Month columns: Jan, Feb, Mar...
    FINANCE_TRANSACTIONAL = "FINANCE_TRANSACTIONAL"  # Columns: Date, Entity, KPI, Value
    HR_HEADCOUNT = "HR_HEADCOUNT"
    OPS_VOLUME = "OPS_VOLUME"
    UNKNOWN = "UNKNOWN"


class IngestionStatus(str, enum.Enum):
    """Status of file/sheet ingestion"""
    PENDING = "PENDING"
    SCANNING = "SCANNING"
    PROFILING = "PROFILING"
    MAPPING = "MAPPING"
    LOADING = "LOADING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class LoadStatus(str, enum.Enum):
    """Status of fact table records"""
    DRAFT = "DRAFT"          # Loaded but not validated
    VALIDATED = "VALIDATED"  # Passed QA checks
    REJECTED = "REJECTED"    # Failed QA checks


# ============================================================================
# CATALOG TABLES (Excel file metadata)
# ============================================================================

class FileCatalog(Base):
    """
    Catalog of Excel files found in base_data/ folder
    """
    __tablename__ = "file_catalog"
    
    id = Column(Integer, primary_key=True, index=True)
    file_path = Column(String(1000), nullable=False, unique=True, index=True)
    file_name = Column(String(500), nullable=False)
    file_size_mb = Column(Float)
    last_modified_at = Column(DateTime(timezone=True))
    
    # Ingestion tracking
    ingestion_status = Column(SQLEnum(IngestionStatus), default=IngestionStatus.PENDING)
    ingestion_error = Column(Text, nullable=True)
    ingestion_started_at = Column(DateTime(timezone=True), nullable=True)
    ingestion_completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    sheets = relationship("SheetCatalog", back_populates="file", cascade="all, delete-orphan")


class SheetCatalog(Base):
    """
    Catalog of individual sheets within Excel files
    """
    __tablename__ = "sheet_catalog"
    
    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(Integer, ForeignKey("file_catalog.id", ondelete="CASCADE"), nullable=False)
    sheet_name = Column(String(200), nullable=False)
    
    # Sheet dimensions
    rows = Column(Integer)
    columns = Column(Integer)
    
    # Profiling results
    sheet_type = Column(SQLEnum(SheetType), default=SheetType.UNKNOWN)
    profile_status = Column(SQLEnum(IngestionStatus), default=IngestionStatus.PENDING)
    column_metadata = Column(JSON, nullable=True)  # {col_name: data_type, ...}
    detected_patterns = Column(JSON, nullable=True)  # Pattern detection results
    
    # Processing
    processing_error = Column(Text, nullable=True)
    processed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    file = relationship("FileCatalog", back_populates="sheets")


# ============================================================================
# DIMENSION TABLES
# ============================================================================

class DimEntity(Base):
    """
    Dimension table for business entities (departments, products, regions, etc.)
    """
    __tablename__ = "dim_entity"
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(500), nullable=False)
    entity_type = Column(String(100))  # e.g., "department", "product", "region"
    parent_id = Column(Integer, ForeignKey("dim_entity.id"), nullable=True)
    
    # Hierarchy
    level = Column(Integer, default=0)  # 0 = top level
    path = Column(String(1000))  # /parent/child/grandchild
    
    # Metadata
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class DimTime(Base):
    """
    Time dimension table (pre-populated with dates)
    """
    __tablename__ = "dim_time"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, unique=True, nullable=False, index=True)
    year = Column(Integer, nullable=False, index=True)
    quarter = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False, index=True)
    month_name = Column(String(20))  # "January", "February", etc.
    day = Column(Integer, nullable=False)
    day_of_week = Column(Integer)  # 1=Monday, 7=Sunday
    day_name = Column(String(20))  # "Monday", "Tuesday", etc.
    week_of_year = Column(Integer)
    is_weekend = Column(Boolean)
    
    # Fiscal periods (if different from calendar)
    fiscal_year = Column(Integer, nullable=True)
    fiscal_quarter = Column(Integer, nullable=True)
    fiscal_month = Column(Integer, nullable=True)


# ============================================================================
# FACT TABLES (Canonical data warehouse)
# ============================================================================

class LoadBatch(Base):
    """
    Track ETL batch loads
    """
    __tablename__ = "load_batch"
    
    id = Column(Integer, primary_key=True, index=True)
    batch_name = Column(String(200))
    sheet_id = Column(Integer, ForeignKey("sheet_catalog.id"), nullable=True)
    records_loaded = Column(Integer, default=0)
    records_rejected = Column(Integer, default=0)
    load_status = Column(SQLEnum(LoadStatus), default=LoadStatus.DRAFT)
    
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)


class FactFinanceKPI(Base):
    """
    Fact table for financial KPIs
    
    Examples:
    - Revenue, Cost, Profit by entity/month
    - Budget vs Actual comparisons
    - Forecasts
    """
    __tablename__ = "fact_finance_kpi"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Dimensions
    entity = Column(String(200), index=True)  # Department, product, region
    kpi_name = Column(String(200), nullable=False, index=True)  # "Revenue", "Cost", etc.
    scenario = Column(String(100), index=True)  # "Actual", "Budget", "Forecast"
    
    # Time
    year = Column(Integer, nullable=False, index=True)
    month = Column(Integer, nullable=False, index=True)  # 1-12
    date_id = Column(Integer, ForeignKey("dim_time.id"), nullable=True)
    
    # Value
    value = Column(Numeric(20, 2), nullable=False)  # High precision for financials
    currency = Column(String(3), default="USD")  # ISO currency code
    
    # Lineage (track data source)
    source_file_id = Column(Integer, ForeignKey("file_catalog.id"))
    source_sheet_id = Column(Integer, ForeignKey("sheet_catalog.id"))
    load_batch_id = Column(Integer, ForeignKey("load_batch.id"))
    
    # Quality
    load_status = Column(SQLEnum(LoadStatus), default=LoadStatus.DRAFT)
    validation_errors = Column(JSON, nullable=True)  # List of QA issues
    
    # Metadata
    last_updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Indexes for common queries
    __table_args__ = (
        # Unique constraint to prevent duplicates
        # (entity, kpi_name, scenario, year, month, load_batch_id),
    )


class FactOpsKPI(Base):
    """
    Fact table for operational KPIs
    
    Examples:
    - Volume, throughput, capacity
    - Order counts, shipments
    - Customer metrics
    """
    __tablename__ = "fact_ops_kpi"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Dimensions
    entity = Column(String(200), index=True)
    kpi_name = Column(String(200), nullable=False, index=True)
    scenario = Column(String(100), index=True)
    
    # Time
    year = Column(Integer, nullable=False, index=True)
    month = Column(Integer, nullable=False, index=True)
    date_id = Column(Integer, ForeignKey("dim_time.id"), nullable=True)
    
    # Value
    value = Column(Numeric(20, 2), nullable=False)
    unit = Column(String(50))  # "units", "hours", "count", etc.
    
    # Lineage
    source_file_id = Column(Integer, ForeignKey("file_catalog.id"))
    source_sheet_id = Column(Integer, ForeignKey("sheet_catalog.id"))
    load_batch_id = Column(Integer, ForeignKey("load_batch.id"))
    
    # Quality
    load_status = Column(SQLEnum(LoadStatus), default=LoadStatus.DRAFT)
    validation_errors = Column(JSON, nullable=True)
    
    # Metadata
    last_updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class FactHRKPI(Base):
    """
    Fact table for HR KPIs
    
    Examples:
    - Headcount by department
    - Hires, attrition, turnover
    - Compensation metrics
    """
    __tablename__ = "fact_hr_kpi"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Dimensions
    entity = Column(String(200), index=True)  # Department, location
    kpi_name = Column(String(200), nullable=False, index=True)  # "Headcount", "Attrition", etc.
    scenario = Column(String(100), index=True)
    
    # Time
    year = Column(Integer, nullable=False, index=True)
    month = Column(Integer, nullable=False, index=True)
    date_id = Column(Integer, ForeignKey("dim_time.id"), nullable=True)
    
    # Value
    value = Column(Numeric(20, 2), nullable=False)
    unit = Column(String(50))  # "employees", "percentage", etc.
    
    # Lineage
    source_file_id = Column(Integer, ForeignKey("file_catalog.id"))
    source_sheet_id = Column(Integer, ForeignKey("sheet_catalog.id"))
    load_batch_id = Column(Integer, ForeignKey("load_batch.id"))
    
    # Quality
    load_status = Column(SQLEnum(LoadStatus), default=LoadStatus.DRAFT)
    validation_errors = Column(JSON, nullable=True)
    
    # Metadata
    last_updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


# ============================================================================
# LEGACY MODELS (keeping for backward compatibility)
# ============================================================================

class ExcelFile(Base):
    """
    Legacy: Catalog of uploaded Excel files (from API uploads)
    Use FileCatalog for scanned files instead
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
    schema_fingerprint = Column(String(64))
    
    # Processing status
    is_processed = Column(Boolean, default=False)
    processing_error = Column(Text, nullable=True)
    
    # Metadata as JSON
    metadata = Column(JSON, nullable=True)


class MetricDefinition(Base):
    """
    Semantic layer: Business metrics and their definitions
    
    Example:
        metric_name: "Net_Profit_YTD"
        business_name: "Net Profit (Year-to-Date)"
        business_definition: "Total revenue minus total costs for current year to date"
        sql_expression: "SUM(CASE WHEN kpi_name = 'Revenue' THEN value ELSE -value END)"
        filters_json: {"scenario": "Actual", "year": 2024}
        grain: "monthly"
    """
    __tablename__ = "metric_definitions"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Technical name (used in queries)
    metric_name = Column(String(200), unique=True, nullable=False, index=True)
    
    # Business-friendly naming
    business_name = Column(String(300), nullable=False)  # Display name
    business_definition = Column(Text, nullable=False)   # What it means
    
    # SQL generation
    sql_expression = Column(Text, nullable=False)  # Aggregation expression
    filters_json = Column(JSON, nullable=True)     # Default filters
    
    # Time grain
    grain = Column(String(50), default="monthly")  # "monthly", "quarterly", "yearly", "daily"
    
    # Metadata
    category = Column(String(100))  # "Finance", "Operations", "HR"
    unit = Column(String(50))       # "USD", "employees", "units"
    owner = Column(String(200))     # Responsible person/team
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Legacy fields (for backward compatibility)
    description = Column(Text, nullable=True)    # Same as business_definition
    aliases = Column(JSON, nullable=True)        # Alternative names
    sql_template = Column(Text, nullable=True)   # Full SQL template
    aggregation = Column(String(50), nullable=True)  # "sum", "avg", "count"
    depends_on_tables = Column(JSON, nullable=True)  # Table dependencies
    depends_on_metrics = Column(JSON, nullable=True) # Metric dependencies
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class QueryPlan(Base):
    """
    Generated SQL query plans for CEO questions
    """
    __tablename__ = "query_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Question
    question = Column(Text, nullable=False)
    intent = Column(String(200))
    
    # Identified metrics
    metrics = Column(JSON, nullable=True)
    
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
    
    Example:
        metric_name: "Net_Profit"
        entity: "Department A"
        period_type: "monthly"
        period_start: "2024-01-01"
        period_end: "2024-01-31"
        current_value: 150000
        previous_value: 180000
        absolute_change: -30000
        percent_change: -16.67
        severity_score: 85  # High severity
    """
    __tablename__ = "proactive_insights"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Metric identification
    metric_name = Column(String(200), nullable=False, index=True)
    entity = Column(String(200), index=True)  # Department, region, product
    
    # Time period
    period_type = Column(String(50), nullable=False)  # "monthly", "weekly", "quarterly"
    period_start = Column(DateTime(timezone=True), nullable=False, index=True)
    period_end = Column(DateTime(timezone=True), nullable=False)
    
    # Numeric values
    current_value = Column(Numeric(20, 2), nullable=False)
    previous_value = Column(Numeric(20, 2), nullable=True)
    absolute_change = Column(Numeric(20, 2), nullable=True)
    percent_change = Column(Float, nullable=True)
    
    # Severity scoring (0-100, higher = more important)
    severity_score = Column(Float, nullable=False, default=50.0, index=True)
    
    # Formatted content (generated by LLM)
    title = Column(String(300), nullable=True)  # CEO-friendly title
    description = Column(Text, nullable=True)   # 1-3 line explanation
    suggested_question = Column(Text, nullable=True)  # Follow-up question
    
    # Recommendations (JSON)
    recommendations = Column(JSON, nullable=True)  # RecommendationPayload structure
    
    # Context and raw data
    raw_context_json = Column(JSON, nullable=True)  # Breakdown, detailed data
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    is_active = Column(Boolean, default=True, index=True)
    detector_name = Column(String(100), nullable=True)  # Which detector found this
    
    # Legacy fields (for backward compatibility)
    category = Column(String(100), nullable=True)
    metric_value = Column(Float, nullable=True)
    metric_change_pct = Column(Float, nullable=True)
    confidence_score = Column(Float, nullable=True)
    recommended_action = Column(Text, nullable=True)
    data_sources = Column(JSON, nullable=True)
    generated_at = Column(DateTime(timezone=True), nullable=True)
    priority = Column(Integer, nullable=True)


# ============================================================================
# CHAT SESSION MEMORY
# ============================================================================

class ChatSession(Base):
    """
    Chat sessions for conversation history tracking
    
    Supports session memory for context-aware conversations
    """
    __tablename__ = "chat_sessions"
    
    id = Column(String(100), primary_key=True)  # UUID
    user_id = Column(String(100), index=True, nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    last_active_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), index=True)
    
    # Relationships
    messages = relationship(
        "ChatMessage", 
        back_populates="session", 
        cascade="all, delete-orphan",
        order_by="ChatMessage.timestamp",
        lazy="selectin"  # Eager load messages with session
    )


class ChatMessage(Base):
    """
    Individual messages within a chat session
    
    Ordered by timestamp for conversation history
    """
    __tablename__ = "chat_messages"
    __table_args__ = (
        Index('ix_chat_messages_session_timestamp', 'session_id', 'timestamp'),
    )
    
    id = Column(Integer, primary_key=True)
    session_id = Column(String(100), ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Message content
    role = Column(String(20), nullable=False, index=True)  # "user", "assistant", "system"
    content = Column(Text, nullable=False)
    
    # Metadata (optional debug info)
    metadata = Column(JSON, nullable=True)  # Intent, metrics used, SQL executed, etc.
    
    # Timestamp for ordering
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    session = relationship("ChatSession", back_populates="messages")
