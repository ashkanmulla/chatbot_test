"""
Metric Catalog Management
Define and manage business metrics in semantic layer
"""
from typing import List, Dict, Optional
from sqlalchemy.orm import Session


class MetricCatalog:
    """
    Semantic layer for business metrics
    """
    
    def __init__(self, db: Session):
        self.db = db
        # TODO: Load metrics from database on initialization
        self.metrics = {}
    
    def add_metric(
        self,
        name: str,
        description: str,
        sql_template: str,
        category: str,
        unit: str,
        aliases: List[str] = None
    ) -> int:
        """
        Add new metric to catalog
        
        Example:
            name: "total_revenue"
            description: "Total revenue across all regions"
            sql_template: "SELECT SUM(amount) FROM sales WHERE date >= {start_date} AND date <= {end_date}"
            category: "Finance"
            unit: "USD"
            aliases: ["revenue", "total sales", "sales total"]
        
        TODO: Implement metric creation
        TODO: Validate SQL template syntax
        TODO: Store in database
        """
        raise NotImplementedError("TODO: Implement metric creation")
    
    def find_metrics(self, query: str) -> List[Dict]:
        """
        Find metrics relevant to a natural language query
        
        Uses:
            - Exact name matching
            - Alias matching
            - Semantic similarity (embeddings)
            - Category filtering
        
        TODO: Implement metric search
        TODO: Use Ollama embeddings for semantic matching
        """
        raise NotImplementedError("TODO: Implement metric search")
    
    def get_metric_sql(
        self,
        metric_name: str,
        parameters: Dict
    ) -> str:
        """
        Generate SQL for a metric with specific parameters
        
        Args:
            metric_name: Name of metric
            parameters: Dict of parameter values to fill template
        
        Returns:
            Executable SQL query
        
        TODO: Implement SQL generation from template
        TODO: Handle parameter injection safely
        """
        raise NotImplementedError("TODO: Implement SQL generation")
