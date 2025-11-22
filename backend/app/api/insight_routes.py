"""
Proactive Insights API endpoints
Generate and serve top insights for CEO dashboard
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.db.connection import get_db
from app.db.schemas import InsightsResponse, InsightCard
from app.config import settings

router = APIRouter()


@router.get("/", response_model=InsightsResponse)
async def get_insights(
    limit: int = settings.PROACTIVE_INSIGHTS_COUNT,
    db: Session = Depends(get_db)
):
    """
    Get top N proactive insights for CEO dashboard
    
    These appear on the home screen under "Good morning"
    
    TODO: Implement insight generation engine
    TODO: Query from database (ProactiveInsight model)
    TODO: Rank by priority and recency
    """
    
    # Placeholder insights
    placeholder_insights = [
        InsightCard(
            id=1,
            title="Revenue trending upward",
            description="Q4 revenue is 15% above target, driven by strong performance in Region A",
            category="opportunity",
            metric_value=2.5e6,
            metric_change_pct=15.0,
            recommended_action="Consider increasing marketing spend in Region A",
            priority=1
        ),
        InsightCard(
            id=2,
            title="Cost overrun detected",
            description="Operating expenses in Department X are 8% over budget this month",
            category="risk",
            metric_value=450000,
            metric_change_pct=8.0,
            recommended_action="Review Department X spending and identify cost-saving opportunities",
            priority=2
        ),
    ]
    
    return InsightsResponse(
        insights=placeholder_insights[:limit],
        generated_at=datetime.now(),
        refresh_interval_hours=settings.INSIGHT_REFRESH_INTERVAL_HOURS
    )


@router.post("/refresh")
async def refresh_insights(
    db: Session = Depends(get_db)
):
    """
    Manually trigger insight regeneration
    
    This is an admin endpoint that:
    1. Analyzes current data across all sources
    2. Identifies anomalies, trends, risks, opportunities
    3. Generates new insight cards
    4. Stores in database
    
    TODO: Implement insight engine
    TODO: Add background task processing
    """
    
    return {
        "status": "started",
        "message": "Insight regeneration started in background",
        "note": "TODO: Implement actual insight engine"
    }
