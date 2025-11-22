"""
Admin API endpoints
System management, file uploads, metric definitions
"""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.db.connection import get_db
from app.db.schemas import (
    SystemStatus,
    ExcelUploadResponse,
    ExcelFileInfo,
    MetricDefinitionCreate,
    MetricDefinitionResponse
)
from app.config import settings

router = APIRouter()


@router.get("/status", response_model=SystemStatus)
async def get_system_status(db: Session = Depends(get_db)):
    """
    Get overall system health and statistics
    TODO: Implement actual health checks
    """
    return SystemStatus(
        status="healthy",
        database_connected=True,  # TODO: Test actual DB connection
        ollama_available=False,  # TODO: Check Ollama health
        vector_store_initialized=False,  # TODO: Check vector store
        total_excel_files=0,  # TODO: Count from database
        total_metrics=0,  # TODO: Count from database
        last_insight_generation=None
    )


@router.post("/upload/excel", response_model=ExcelUploadResponse)
async def upload_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload Excel file for processing
    
    Workflow:
    1. Save file to upload directory
    2. Create ExcelFile record in database
    3. Queue for processing (profiling, mapping, canonical transformation)
    
    TODO: Implement file saving
    TODO: Implement background processing queue
    TODO: Add file validation
    """
    
    # Validate file type
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="Only Excel files (.xlsx, .xls) are allowed")
    
    return ExcelUploadResponse(
        file_id=0,
        filename=file.filename,
        status="uploaded",
        message="TODO: Implement actual file processing"
    )


@router.get("/excel", response_model=List[ExcelFileInfo])
async def list_excel_files(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List all uploaded Excel files
    TODO: Query from ExcelFile model
    """
    return []


@router.post("/metrics", response_model=MetricDefinitionResponse)
async def create_metric(
    metric: MetricDefinitionCreate,
    db: Session = Depends(get_db)
):
    """
    Create new metric definition in semantic layer
    TODO: Implement metric creation
    TODO: Validate SQL template
    """
    raise HTTPException(status_code=501, detail="Not implemented yet")


@router.get("/metrics", response_model=List[MetricDefinitionResponse])
async def list_metrics(
    category: str = None,
    db: Session = Depends(get_db)
):
    """
    List all metric definitions
    TODO: Query from MetricDefinition model
    """
    return []
