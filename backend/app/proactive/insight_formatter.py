"""
Insight Formatter
Format insights for display on frontend
"""
from typing import Dict


class InsightFormatter:
    """
    Format insights for CEO dashboard
    """
    
    def format_for_card(self, insight_data: Dict) -> Dict:
        """
        Format insight for dashboard card
        
        Input: Raw insight data from engine
        Output: Frontend-ready card format
            {
                "title": str (short, catchy)
                "description": str (clear explanation)
                "category": str ("risk" | "opportunity" | "trend")
                "metric_value": float
                "metric_change_pct": float
                "recommended_action": str
                "priority": int (1-10)
            }
        
        TODO: Implement formatting logic
        TODO: Use LLM to generate catchy titles
        TODO: Ensure descriptions are CEO-friendly (not technical)
        """
        raise NotImplementedError("TODO: Implement insight formatting")
    
    def generate_title(self, insight_data: Dict) -> str:
        """
        Generate catchy, informative title
        
        Examples:
            - "Revenue up 15% in Q4"
            - "Cost overrun in Dept X"
            - "Strong growth in Region A"
        
        TODO: Use LLM to generate titles
        """
        raise NotImplementedError("TODO: Implement title generation")
    
    def generate_description(self, insight_data: Dict) -> str:
        """
        Generate clear, concise description
        
        Should:
            - Explain the insight
            - Provide context
            - Highlight key numbers
        
        TODO: Use LLM to generate descriptions
        """
        raise NotImplementedError("TODO: Implement description generation")
    
    def suggest_action(self, insight_data: Dict) -> str:
        """
        Suggest recommended action for CEO
        
        Examples:
            - "Review budget allocation for next quarter"
            - "Consider expanding operations in Region A"
            - "Investigate causes of cost increase"
        
        TODO: Use LLM to generate actionable recommendations
        """
        raise NotImplementedError("TODO: Implement action suggestion")
