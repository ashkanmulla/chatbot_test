"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# Chat Schemas
class ChatMessage(BaseModel):
    """Single chat message"""
    role: str = Field(..., description="'user' or 'assistant'")
    content: str = Field(..., description="Message content")
    timestamp: Optional[datetime] = None


class ChatRequest(BaseModel):
    """Request for chat endpoint"""
    message: str = Field(..., min_length=1, description="User question")
    session_id: Optional[str] = Field(None, description="Session ID for context")
    use_web_search: bool = Field(False, description="Enable web search")
    stream: bool = Field(True, description="Stream response via SSE")


class ChatResponse(BaseModel):
    """Response from chat endpoint"""
    message: str = Field(..., description="Assistant response")
    reasoning: Optional[str] = Field(None, description="Reasoning trace")
    sql_query: Optional[str] = Field(None, description="Generated SQL query")
    data: Optional[List[Dict[str, Any]]] = Field(None, description="Query results")
    sources: Optional[List[str]] = Field(None, description="Data sources used")
    session_id: str = Field(..., description="Session ID")


# Insight Schemas
class InsightCard(BaseModel):
    """Single proactive insight card"""
    id: int
    title: str
    description: str
    category: str  # "risk", "opportunity", "trend", etc.
    metric_value: Optional[float] = None
    metric_change_pct: Optional[float] = None
    recommended_action: Optional[str] = None
    priority: int = Field(5, ge=1, le=10)


class InsightsResponse(BaseModel):
    """Response with top N insights"""
    insights: List[InsightCard]
    generated_at: datetime
    refresh_interval_hours: int


# Excel Upload Schemas
class ExcelUploadRequest(BaseModel):
    """Request to upload Excel file"""
    filename: str
    process_immediately: bool = Field(True, description="Start processing after upload")


class ExcelUploadResponse(BaseModel):
    """Response after Excel upload"""
    file_id: int
    filename: str
    status: str
    message: str


class ExcelFileInfo(BaseModel):
    """Information about an uploaded Excel file"""
    id: int
    filename: str
    file_size_mb: float
    num_sheets: int
    total_rows: int
    is_processed: bool
    upload_date: datetime


# Metric Schemas
class MetricDefinitionCreate(BaseModel):
    """Create new metric definition"""
    metric_name: str
    description: str
    sql_template: str
    category: Optional[str] = None
    unit: Optional[str] = None
    aliases: Optional[List[str]] = None


class MetricDefinitionResponse(BaseModel):
    """Metric definition response"""
    id: int
    metric_name: str
    description: str
    category: Optional[str]
    unit: Optional[str]
    created_at: datetime


# Admin Schemas
class SystemStatus(BaseModel):
    """System health status"""
    status: str
    database_connected: bool
    ollama_available: bool
    vector_store_initialized: bool
    total_excel_files: int
    total_metrics: int
    last_insight_generation: Optional[datetime] = None


# TODO: Add more schemas as API expands
