"""
Standard Prompt Safety Templates
ALL LLM prompts must use these templates to prevent numeric hallucination
"""
from typing import Dict, Any, List


class PromptSafety:
    """
    Standard safety instructions for ALL LLM prompts
    
    CEO Safety Guarantee:
    - Explicit instructions not to invent numbers
    - Clear handling of missing data
    - Conservative behavior enforced
    """
    
    SAFETY_INSTRUCTIONS = """
CRITICAL SAFETY RULES:
1. Do NOT invent or modify any numeric values
2. Use ONLY the numbers provided in the INPUT DATA section below
3. If any required number is missing, explicitly state: "Data for [metric] in [period] is not available"
4. Do NOT guess, estimate, or approximate numeric values
5. Do NOT perform calculations beyond what is explicitly shown
6. If uncertain about data, be explicit about the uncertainty
"""
    
    FORMATTING_SAFETY = """
FORMATTING RULES:
1. Copy numeric values EXACTLY as provided
2. You may format numbers with commas (e.g., 1234567 → 1,234,567)
3. You may round to 2 decimal places for display
4. Do NOT change the magnitude or value
5. If a number is marked as N/A or missing, keep it as N/A
"""
    
    MISSING_DATA_TEMPLATE = """
If data is incomplete or missing:
- Respond with: "Data for this KPI and period is not available or incomplete in the warehouse."
- Do NOT fabricate placeholder values
- Do NOT use phrases like "approximately" or "estimated"
- Be explicit about what is missing
"""
    
    @staticmethod
    def wrap_prompt(
        task_description: str,
        input_data: Dict[str, Any],
        output_format: str,
        additional_context: str = ""
    ) -> str:
        """
        Wrap a prompt with safety instructions
        
        Args:
            task_description: What the LLM should do
            input_data: All data provided to LLM (MUST include all numbers)
            output_format: Expected output format
            additional_context: Optional additional instructions
        
        Returns:
            Complete safe prompt
        """
        import json
        
        prompt = f"""{PromptSafety.SAFETY_INSTRUCTIONS}

{PromptSafety.FORMATTING_SAFETY}

{PromptSafety.MISSING_DATA_TEMPLATE}

====================
TASK:
{task_description}

====================
INPUT DATA (DO NOT MODIFY THESE VALUES):
{json.dumps(input_data, indent=2)}

====================
OUTPUT FORMAT:
{output_format}

{additional_context if additional_context else ""}

====================
IMPORTANT: Verify that every number in your response comes from the INPUT DATA above.
"""
        return prompt
    
    @staticmethod
    def create_ceo_formatting_prompt(
        metric_name: str,
        entity: Optional[str],
        period: str,
        current_value: float,
        previous_value: Optional[float],
        percent_change: Optional[float],
        additional_metrics: Dict[str, float] = None
    ) -> str:
        """
        Create a safe prompt for CEO-facing text formatting
        
        Args:
            metric_name: Name of metric
            entity: Entity (department, product, etc.)
            period: Time period
            current_value: Current value (VERIFIED)
            previous_value: Previous value (VERIFIED)
            percent_change: Percentage change (VERIFIED)
            additional_metrics: Additional metrics (VERIFIED)
        
        Returns:
            Safe prompt with all numbers pre-populated
        """
        input_data = {
            "metric": metric_name,
            "entity": entity or "All",
            "period": period,
            "current_value": current_value,
            "previous_value": previous_value if previous_value is not None else "N/A",
            "percent_change": f"{percent_change:+.1f}%" if percent_change is not None else "N/A"
        }
        
        if additional_metrics:
            input_data["additional_metrics"] = additional_metrics
        
        task = """Generate a clear, concise summary for a CEO dashboard.
- Title: One line (max 60 characters)
- Description: 1-3 sentences explaining the insight
- Suggested Question: One follow-up question the CEO might ask"""
        
        output_format = """{
  "title": "...",
  "description": "...",
  "suggested_question": "..."
}"""
        
        return PromptSafety.wrap_prompt(task, input_data, output_format)
    
    @staticmethod
    def create_recommendation_prompt(
        metric_name: str,
        current_value: float,
        previous_value: Optional[float],
        percent_change: Optional[float],
        context: Dict[str, Any]
    ) -> str:
        """
        Create a safe prompt for recommendation generation
        
        Args:
            metric_name: Name of metric
            current_value: Current value (VERIFIED)
            previous_value: Previous value (VERIFIED)
            percent_change: Percentage change (VERIFIED)
            context: Additional context (VERIFIED)
        
        Returns:
            Safe prompt for recommendations
        """
        input_data = {
            "metric": metric_name,
            "current_value": current_value,
            "previous_value": previous_value if previous_value is not None else "N/A",
            "percent_change": f"{percent_change:+.1f}%" if percent_change is not None else "N/A",
            "context": context
        }
        
        task = """Based ONLY on the numeric data provided, generate safe recommendations.

Do NOT assume causes like:
- Employee morale
- Market conditions (unless explicitly in context)
- Personal performance
- Political factors

If data is insufficient for a recommendation, say so clearly."""
        
        output_format = """{
  "summary": "One sentence describing what the numbers show",
  "diagnosis": "Pattern evident from data alone (optional)",
  "opportunities": "Potential upside (optional)",
  "risks": "Potential downside (optional)",
  "recommended_actions": ["Action 1", "Action 2"] or []
}"""
        
        return PromptSafety.wrap_prompt(task, input_data, output_format)


# Convenience function
def create_safe_prompt(task: str, data: Dict[str, Any], output: str) -> str:
    """Create a safe prompt with standard safety wrapper"""
    return PromptSafety.wrap_prompt(task, data, output)
