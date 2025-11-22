"""
Recommendation Generation
Safe, data-driven recommendations for insights
"""
from typing import Dict, List, Optional
from pydantic import BaseModel

from app.llm.ollama_client import get_reasoning_llm


class RecommendationContext(BaseModel):
    """
    Context for generating recommendations
    """
    kpi_name: str
    entity: Optional[str]
    period: str
    current_value: float
    previous_value: Optional[float]
    percent_change: Optional[float]
    scenario: str = "Actual"
    
    # Optional additional context
    vs_budget: Optional[float] = None
    vs_last_year: Optional[float] = None
    trend_months: Optional[List[float]] = None
    breakdown: Optional[Dict] = None


class RecommendationPayload(BaseModel):
    """
    Structured recommendation output
    """
    summary: str
    diagnosis: Optional[str] = None
    opportunities: Optional[str] = None
    risks: Optional[str] = None
    recommended_actions: List[str] = []


def generate_recommendations(context: RecommendationContext) -> RecommendationPayload:
    """
    Generate safe, data-driven recommendations
    
    Rules:
    - Do NOT invent numeric values
    - Base all comments only on given numbers and clear patterns
    - Do NOT assume causes like morale, politics, or personal performance
    - If data is ambiguous, say that clearly and avoid guessing
    
    Args:
        context: Numeric context for the recommendation
    
    Returns:
        RecommendationPayload with summary, diagnosis, opportunities, risks, actions
    """
    llm = get_reasoning_llm()
    
    # Build prompt with strict instructions
    prev_value_str = f"{context.previous_value:,.2f}" if context.previous_value is not None else "N/A"
    change_str = f"{context.percent_change:+.1f}%" if context.percent_change is not None else "N/A"
    vs_budget_str = f"- vs Budget: {context.vs_budget:+.1f}%" if context.vs_budget is not None else ""
    vs_last_year_str = f"- vs Last Year: {context.vs_last_year:+.1f}%" if context.vs_last_year is not None else ""
    trend_str = f"- Trend (last months): {context.trend_months}" if context.trend_months else ""
    
    prompt = f"""You are a business analyst providing insights to a CEO.

GIVEN DATA (DO NOT MODIFY OR INVENT NUMBERS):
- Metric: {context.kpi_name}
- Entity: {context.entity or "All"}
- Period: {context.period}
- Current Value: {context.current_value:,.2f}
- Previous Value: {prev_value_str}
- Change: {change_str}
{vs_budget_str}
{vs_last_year_str}
{trend_str}

STRICT RULES:
1. Use ONLY the numbers provided above
2. Do NOT invent causes, reasons, or external factors
3. Do NOT assume employee morale, market conditions, or other unverified factors
4. If data is insufficient to make a recommendation, say so clearly
5. Keep recommendations concrete and data-driven

Generate a JSON response with:
1. "summary": One sentence describing what the numbers show
2. "diagnosis": (Optional) What pattern is evident from the data alone
3. "opportunities": (Optional) Potential upside if numbers suggest improvement
4. "risks": (Optional) Potential downside if numbers suggest concern
5. "recommended_actions": Array of 1-3 concrete next steps based ONLY on the data

If the data does not clearly indicate a specific action, return empty recommended_actions array.

Respond ONLY with valid JSON matching this structure:
{{
  "summary": "...",
  "diagnosis": "...",
  "opportunities": "...",
  "risks": "...",
  "recommended_actions": ["...", "..."]
}}
"""
    
    try:
        # Generate recommendation
        response = llm.invoke(prompt)
        
        # Parse JSON response
        import json
        
        # Clean response (remove markdown code blocks if present)
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        response = response.strip()
        
        data = json.loads(response)
        
        return RecommendationPayload(**data)
        
    except Exception as e:
        # Fallback: Safe default response
        print(f"⚠️  Recommendation generation failed: {str(e)}")
        
        # Create safe default based on change direction
        if context.percent_change is not None:
            if abs(context.percent_change) < 5:
                summary = f"{context.kpi_name} is relatively stable at {context.current_value:,.0f}"
                actions = []
            elif context.percent_change > 0:
                if context.kpi_name in ["Revenue", "Profit"]:
                    summary = f"{context.kpi_name} increased by {context.percent_change:.1f}% to {context.current_value:,.0f}"
                    actions = ["Monitor if this growth is sustainable", "Analyze drivers of increase"]
                else:
                    summary = f"{context.kpi_name} increased by {context.percent_change:.1f}% to {context.current_value:,.0f}"
                    actions = ["Investigate cause of increase", "Review if within acceptable range"]
            else:
                summary = f"{context.kpi_name} decreased by {abs(context.percent_change):.1f}% to {context.current_value:,.0f}"
                actions = ["Investigate cause of decrease", "Review detailed breakdown by category"]
        else:
            summary = f"{context.kpi_name} is at {context.current_value:,.0f}"
            actions = []
        
        return RecommendationPayload(
            summary=summary,
            diagnosis=None,
            opportunities=None,
            risks=None,
            recommended_actions=actions
        )
