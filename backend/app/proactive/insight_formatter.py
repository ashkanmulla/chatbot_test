"""
Insight Formatter
Format insights with LLM for CEO consumption
"""
from typing import Dict, Optional
from pydantic import BaseModel

from app.db.models import ProactiveInsight
from app.llm.ollama_client import get_reasoning_llm
from app.llm.recommendations import generate_recommendations, RecommendationContext, RecommendationPayload


class FormattedInsight(BaseModel):
    """
    CEO-friendly formatted insight
    """
    id: int
    title: str
    description: str
    suggested_question: str
    metric_name: str
    entity: Optional[str]
    period_start: str
    period_end: str
    current_value: float
    percent_change: Optional[float]
    severity_score: float
    recommendations: Optional[RecommendationPayload] = None


def format_insight_for_ceo(insight: ProactiveInsight) -> FormattedInsight:
    """
    Format insight for CEO dashboard card
    
    Uses LLM to generate:
    - title: One-line summary
    - description: 1-3 lines (what + impact)
    - suggested_question: Natural language drill-down question
    - recommendations: Safe, data-driven recommendations
    
    Args:
        insight: Raw ProactiveInsight from database
    
    Returns:
        FormattedInsight ready for frontend
    """
    llm = get_reasoning_llm()
    
    # Build context with None guards
    metric_display = insight.metric_name.replace("_", " ")
    entity_display = f" in {insight.entity}" if insight.entity else ""
    change_display = f"{insight.percent_change:+.1f}%" if insight.percent_change is not None else "N/A"
    
    # Safe numeric conversions
    current_val = float(insight.current_value) if insight.current_value is not None else 0.0
    prev_val_str = f"{float(insight.previous_value):,.2f}" if insight.previous_value is not None else "N/A"
    
    # Build LLM prompt
    prompt = f"""You are formatting a business insight for a CEO dashboard.

GIVEN DATA (DO NOT MODIFY NUMBERS):
- Metric: {metric_display}
- Entity: {insight.entity or "All"}
- Period: {insight.period_start.strftime("%Y-%m-%d")} to {insight.period_end.strftime("%Y-%m-%d")}
- Current Value: {current_val:,.2f}
- Previous Value: {prev_val_str}
- Change: {change_display}
- Severity Score: {insight.severity_score:.0f}/100

INSTRUCTIONS:
1. Generate a SHORT, catchy title (max 60 characters)
2. Generate a clear description (1-3 sentences, max 200 characters)
3. Suggest ONE follow-up question the CEO might ask for drill-down
4. Use ONLY the numbers provided - do NOT invent values
5. Be professional and concise

Respond ONLY with valid JSON:
{{
  "title": "...",
  "description": "...",
  "suggested_question": "..."
}}
"""
    
    try:
        # Generate formatting
        response = llm.invoke(prompt)
        
        # Parse JSON
        import json
        
        # Clean response
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        response = response.strip()
        
        data = json.loads(response)
        
        title = data.get("title", f"{metric_display} {change_display}{entity_display}")
        description = data.get("description", f"Change of {change_display} detected")
        suggested_question = data.get("suggested_question", f"What caused this change in {metric_display}?")
        
    except Exception as e:
        print(f"⚠️  LLM formatting failed: {str(e)}, using fallback")
        
        # Fallback formatting with None guards
        if insight.percent_change is not None:
            if insight.percent_change > 0:
                direction = "increased" if insight.metric_name not in ["Cost"] else "rose"
            else:
                direction = "decreased" if insight.metric_name not in ["Cost"] else "fell"
            
            title = f"{metric_display} {direction} {abs(insight.percent_change):.0f}%{entity_display}"
            description = f"{metric_display} {direction} by {abs(insight.percent_change):.1f}% to {current_val:,.0f}"
        else:
            title = f"{metric_display}{entity_display}"
            description = f"Current value: {current_val:,.0f}"
        
        suggested_question = f"What are the main drivers of this change in {metric_display}{entity_display}?"
    
    # Generate recommendations
    try:
        rec_context = RecommendationContext(
            kpi_name=insight.metric_name,
            entity=insight.entity,
            period=f"{insight.period_start.strftime('%Y-%m')} to {insight.period_end.strftime('%Y-%m')}",
            current_value=float(insight.current_value),
            previous_value=float(insight.previous_value) if insight.previous_value else None,
            percent_change=insight.percent_change,
            breakdown=insight.raw_context_json
        )
        recommendations = generate_recommendations(rec_context)
    except Exception as e:
        print(f"⚠️  Recommendation generation failed: {str(e)}")
        recommendations = None
    
    return FormattedInsight(
        id=insight.id,
        title=title[:150],  # Truncate if too long
        description=description[:300],  # Truncate if too long
        suggested_question=suggested_question[:200],
        metric_name=insight.metric_name,
        entity=insight.entity,
        period_start=insight.period_start.isoformat(),
        period_end=insight.period_end.isoformat(),
        current_value=float(insight.current_value),
        percent_change=insight.percent_change,
        severity_score=insight.severity_score,
        recommendations=recommendations
    )
