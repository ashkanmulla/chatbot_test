"""
Query Plan Generation
Convert natural language questions to SQL query plans
"""
from typing import Dict, List
from sqlalchemy.orm import Session


class QueryPlanner:
    """
    Generate SQL query plans from natural language
    """
    
    def __init__(self, db: Session, metric_catalog):
        self.db = db
        self.metric_catalog = metric_catalog
    
    def classify_intent(self, question: str) -> str:
        """
        Classify the type of question
        
        Intents:
            - "metric_query": Ask for specific metric value
            - "comparison": Compare metrics across dimensions
            - "trend": Show change over time
            - "ranking": Top/bottom N items
            - "aggregation": Sum/average/count across groups
            - "definition": What is X?
        
        TODO: Implement intent classification using LLM
        TODO: Use few-shot examples for accuracy
        """
        raise NotImplementedError("TODO: Implement intent classification")
    
    def extract_entities(self, question: str) -> Dict:
        """
        Extract key entities from question
        
        Extract:
            - Metrics (e.g., "revenue", "profit margin")
            - Dimensions (e.g., "by region", "by product")
            - Time periods (e.g., "this quarter", "last month")
            - Filters (e.g., "for product X", "in region Y")
            - Aggregations (e.g., "total", "average", "top 10")
        
        TODO: Implement entity extraction using NER or LLM
        """
        raise NotImplementedError("TODO: Implement entity extraction")
    
    def generate_sql(
        self,
        intent: str,
        entities: Dict,
        question: str
    ) -> str:
        """
        Generate SQL query based on intent and entities
        
        Approach:
            1. Identify relevant metrics from catalog
            2. Determine base tables needed
            3. Apply filters and aggregations
            4. Generate SQL using LLM (sqlcoder model)
            5. Validate SQL syntax
        
        TODO: Implement SQL generation using Ollama SQL model
        TODO: Add safety checks (no DROP, DELETE, etc.)
        TODO: Validate against database schema
        """
        raise NotImplementedError("TODO: Implement SQL generation")
    
    def create_plan(self, question: str) -> Dict:
        """
        End-to-end query plan creation
        
        Returns:
            {
                "intent": str,
                "entities": dict,
                "metrics": list,
                "sql": str,
                "explanation": str
            }
        
        TODO: Implement full pipeline
        """
        raise NotImplementedError("TODO: Implement full query planning")
