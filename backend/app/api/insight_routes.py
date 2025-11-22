"""
Proactive Insights API endpoints
Generate and serve top insights for CEO dashboard
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.db.connection import get_db
from app.db.models import ProactiveInsight
from app.proactive.insight_engine import InsightEngine
from app.proactive.insight_formatter import format_insight_for_ceo, FormattedInsight
from app.config import settings

router = APIRouter()


@router.get("/", response_model=List[FormattedInsight])
async def get_home_insights(
    limit: int = 6,
    db: Session = Depends(get_db)
):
    """
    Get top N proactive insights for "Good morning" section
    
    Returns top 6 insights by:
    - severity_score DESC
    - created_at DESC
    
    Each insight is formatted by LLM for CEO consumption
    
    Args:
        limit: Number of insights to return (default 6)
        db: Database session
    
    Returns:
        List of FormattedInsight objects
    """
    # Query top insights
    insights = db.query(ProactiveInsight).filter(
        ProactiveInsight.is_active == True
    ).order_by(
        ProactiveInsight.severity_score.desc(),
        ProactiveInsight.created_at.desc()
    ).limit(limit).all()
    
    # Format for CEO
    formatted_insights = []
    for insight in insights:
        try:
            formatted = format_insight_for_ceo(insight)
            formatted_insights.append(formatted)
        except Exception as e:
            print(f"⚠️  Failed to format insight {insight.id}: {str(e)}")
            continue
    
    return formatted_insights


@router.post("/refresh")
async def refresh_insights(
    db: Session = Depends(get_db)
):
    """
    Manually trigger insight regeneration
    
    This endpoint:
    1. Runs all SQL-based detectors
    2. Generates new ProactiveInsight records
    3. Deactivates stale insights
    
    Returns:
        Summary of insights generated
    """
    try:
        # Initialize engine
        engine = InsightEngine(db)
        
        # Run all detectors
        insights = engine.run_all_detectors()
        
        # Deactivate stale insights (older than 7 days)
        engine.deactivate_stale_insights(days=7)
        
        return {
            "status": "success",
            "insights_generated": len(insights),
            "detectors_run": len(engine.detectors),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Insight generation failed: {str(e)}"
        )


@router.get("/{insight_id}", response_model=FormattedInsight)
async def get_insight_by_id(
    insight_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific insight by ID
    
    Args:
        insight_id: Insight ID
        db: Database session
    
    Returns:
        FormattedInsight
    """
    insight = db.query(ProactiveInsight).filter(
        ProactiveInsight.id == insight_id
    ).first()
    
    if not insight:
        raise HTTPException(status_code=404, detail="Insight not found")
    
    return format_insight_for_ceo(insight)


@router.delete("/{insight_id}")
async def deactivate_insight(
    insight_id: int,
    db: Session = Depends(get_db)
):
    """
    Deactivate (soft delete) an insight
    
    Args:
        insight_id: Insight ID
        db: Database session
    
    Returns:
        Success message
    """
    insight = db.query(ProactiveInsight).filter(
        ProactiveInsight.id == insight_id
    ).first()
    
    if not insight:
        raise HTTPException(status_code=404, detail="Insight not found")
    
    insight.is_active = False
    db.commit()
    
    return {"status": "success", "message": f"Insight {insight_id} deactivated"}
