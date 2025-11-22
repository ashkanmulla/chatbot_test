"""
Proactive Questions API
Generates decision-oriented questions from insights
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import ProactiveInsight
from typing import List
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/proactive", tags=["proactive"])


@router.get("/questions")
async def get_proactive_questions(
    limit: int = 6,
    db: Session = Depends(get_db)
):
    """
    Get proactive decision-oriented questions
    
    Generates questions from top severity insights that prompt CEO decision-making.
    NOT generic dashboard queries - these are ACTION-ORIENTED.
    
    Examples:
    - "Department A's budget variance is -15%. Should we investigate?"
    - "Revenue declining 3 months straight in Product X. Review pricing?"
    - "Profit margin dropped 8% - analyze cost drivers?"
    
    Returns:
        [
            {
                "question": "...",
                "insight_id": 123,
                "severity": 85.5,
                "context": "..."
            }
        ]
    """
    # Get top insights by severity (last 7 days)
    cutoff_date = datetime.now() - timedelta(days=7)
    
    insights = db.query(ProactiveInsight).filter(
        ProactiveInsight.is_active == True,
        ProactiveInsight.created_at >= cutoff_date
    ).order_by(
        ProactiveInsight.severity_score.desc(),
        ProactiveInsight.created_at.desc()
    ).limit(limit).all()
    
    if not insights:
        # Fallback to default proactive questions
        return [
            {
                "question": "What trends should I investigate this week?",
                "insight_id": None,
                "severity": 0,
                "context": "General analysis"
            },
            {
                "question": "Are there any budget variances requiring attention?",
                "insight_id": None,
                "severity": 0,
                "context": "Budget oversight"
            },
            {
                "question": "Which metrics are declining and why?",
                "insight_id": None,
                "severity": 0,
                "context": "Performance monitoring"
            },
            {
                "question": "What opportunities am I missing?",
                "insight_id": None,
                "severity": 0,
                "context": "Opportunity identification"
            },
            {
                "question": "What risks should I be aware of?",
                "insight_id": None,
                "severity": 0,
                "context": "Risk assessment"
            },
            {
                "question": "Where should I focus my attention today?",
                "insight_id": None,
                "severity": 0,
                "context": "Priority setting"
            }
        ]
    
    # Convert insights to proactive questions
    questions = []
    for insight in insights:
        # Use suggested_question if available, otherwise generate
        if insight.suggested_question:
            question_text = insight.suggested_question
        else:
            # Generate question from insight data
            question_text = _generate_question_from_insight(insight)
        
        questions.append({
            "question": question_text,
            "insight_id": insight.id,
            "severity": float(insight.severity_score) if insight.severity_score else 0,
            "context": insight.description or insight.title or ""
        })
    
    return questions


def _generate_question_from_insight(insight: ProactiveInsight) -> str:
    """
    Generate a decision-oriented question from insight
    
    Args:
        insight: ProactiveInsight object
    
    Returns:
        Question string
    """
    metric = insight.metric_name or "metric"
    entity = insight.entity or "overall"
    
    # Extract key terms
    if "variance" in metric.lower() or "budget" in metric.lower():
        return f"{entity}'s {metric} needs review. Should we investigate?"
    
    elif "decline" in metric.lower() or insight.percent_change and insight.percent_change < -10:
        return f"{entity} showing {metric} decline. Review pricing or costs?"
    
    elif "growth" in metric.lower() or insight.percent_change and insight.percent_change > 15:
        return f"{entity}'s {metric} increased significantly. Scale this success?"
    
    elif "margin" in metric.lower():
        return f"{entity} margin changed. Analyze cost drivers?"
    
    else:
        return f"Review {metric} for {entity} - significant pattern detected"


@router.get("/insights/top")
async def get_top_insights(
    limit: int = 6,
    db: Session = Depends(get_db)
):
    """
    Get top insights (for "Good morning" cards)
    
    Returns full insight objects with trace data
    """
    cutoff_date = datetime.now() - timedelta(days=7)
    
    insights = db.query(ProactiveInsight).filter(
        ProactiveInsight.is_active == True,
        ProactiveInsight.created_at >= cutoff_date
    ).order_by(
        ProactiveInsight.severity_score.desc(),
        ProactiveInsight.created_at.desc()
    ).limit(limit).all()
    
    return [
        {
            "id": ins.id,
            "title": ins.title,
            "description": ins.description,
            "suggested_question": ins.suggested_question,
            "metric_name": ins.metric_name,
            "entity": ins.entity,
            "severity_score": float(ins.severity_score) if ins.severity_score else 0,
            "current_value": float(ins.current_value) if ins.current_value else None,
            "previous_value": float(ins.previous_value) if ins.previous_value else None,
            "percent_change": float(ins.percent_change) if ins.percent_change else None,
            "period_start": ins.period_start.isoformat() if ins.period_start else None,
            "period_end": ins.period_end.isoformat() if ins.period_end else None,
            "recommendations": ins.recommendations_json,
            "raw_context": ins.raw_context_json
        }
        for ins in insights
    ]
