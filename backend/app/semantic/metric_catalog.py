"""
Metric Catalog Management
Define and manage business metrics in semantic layer
"""
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from app.db.models import MetricDefinition


class MetricCatalog:
    """
    Semantic layer for business metrics
    
    Provides helpers to:
    - Define metrics with business-friendly names
    - Search metrics by keywords
    - Generate SQL from metric definitions
    - Pre-load metric cache for fast lookups
    """
    
    def __init__(self, db: Session, auto_init: bool = True):
        self.db = db
        self._metric_cache = {}  # In-memory cache for fast lookup
        
        if auto_init:
            self.refresh_cache()
    
    def get_metric_by_name(self, metric_name: str) -> Optional[MetricDefinition]:
        """
        Get metric by exact name
        
        Args:
            metric_name: Technical metric name (e.g., "Net_Profit_YTD")
        
        Returns:
            MetricDefinition or None if not found
        """
        return self.db.query(MetricDefinition).filter(
            MetricDefinition.metric_name == metric_name,
            MetricDefinition.is_active == True
        ).first()
    
    def search_metrics_by_keyword(self, keyword: str) -> List[MetricDefinition]:
        """
        Search metrics by keyword
        
        Searches in:
        - metric_name
        - business_name
        - business_definition
        - aliases (JSON array)
        - category
        
        Args:
            keyword: Search keyword (case-insensitive)
        
        Returns:
            List of matching MetricDefinition records
        """
        keyword_lower = f"%{keyword.lower()}%"
        
        results = self.db.query(MetricDefinition).filter(
            MetricDefinition.is_active == True,
            or_(
                func.lower(MetricDefinition.metric_name).like(keyword_lower),
                func.lower(MetricDefinition.business_name).like(keyword_lower),
                func.lower(MetricDefinition.business_definition).like(keyword_lower),
                func.lower(MetricDefinition.category).like(keyword_lower),
                # For aliases (JSON array), check if keyword is in array
                func.lower(MetricDefinition.aliases.cast(str)).like(keyword_lower)
            )
        ).all()
        
        return results
    
    def create_or_update_metric(
        self,
        metric_name: str,
        business_name: str,
        business_definition: str,
        sql_expression: str,
        filters_json: Dict = None,
        grain: str = "monthly",
        category: str = None,
        unit: str = None,
        owner: str = None,
        aliases: List[str] = None,
        is_active: bool = True
    ) -> MetricDefinition:
        """
        Create or update a metric definition
        
        Args:
            metric_name: Technical name (e.g., "Net_Profit_YTD")
            business_name: Display name (e.g., "Net Profit (Year-to-Date)")
            business_definition: What it means
            sql_expression: Aggregation expression (e.g., "SUM(value)")
            filters_json: Default filters (e.g., {"scenario": "Actual"})
            grain: Time grain ("monthly", "quarterly", "yearly", "daily")
            category: Category (e.g., "Finance")
            unit: Unit (e.g., "USD", "employees")
            owner: Responsible person/team
            aliases: Alternative names
            is_active: Whether metric is active
        
        Returns:
            Created or updated MetricDefinition
        """
        existing = self.get_metric_by_name(metric_name)
        
        if existing:
            # Update existing
            existing.business_name = business_name
            existing.business_definition = business_definition
            existing.sql_expression = sql_expression
            existing.filters_json = filters_json
            existing.grain = grain
            existing.category = category
            existing.unit = unit
            existing.owner = owner
            existing.aliases = aliases
            existing.is_active = is_active
            
            # Update legacy fields for backward compatibility
            existing.description = business_definition
            
            self.db.commit()
            self.db.refresh(existing)
            return existing
        else:
            # Create new
            metric = MetricDefinition(
                metric_name=metric_name,
                business_name=business_name,
                business_definition=business_definition,
                sql_expression=sql_expression,
                filters_json=filters_json,
                grain=grain,
                category=category,
                unit=unit,
                owner=owner,
                aliases=aliases,
                is_active=is_active,
                description=business_definition  # Legacy field
            )
            
            self.db.add(metric)
            self.db.commit()
            self.db.refresh(metric)
            return metric
    
    def get_all_metrics(self, category: str = None) -> List[MetricDefinition]:
        """
        Get all active metrics, optionally filtered by category
        
        Args:
            category: Optional category filter
        
        Returns:
            List of MetricDefinition records
        """
        query = self.db.query(MetricDefinition).filter(
            MetricDefinition.is_active == True
        )
        
        if category:
            query = query.filter(MetricDefinition.category == category)
        
        return query.order_by(MetricDefinition.category, MetricDefinition.metric_name).all()
    
    def delete_metric(self, metric_name: str) -> bool:
        """
        Soft delete a metric (set is_active = False)
        
        Args:
            metric_name: Metric to delete
        
        Returns:
            True if deleted, False if not found
        """
        metric = self.get_metric_by_name(metric_name)
        if metric:
            metric.is_active = False
            self.db.commit()
            return True
        return False
    
    def initialize_defaults(self):
        """
        Initialize catalog with default metrics for CEO analytics
        
        These are common financial and operational metrics that
        work with the canonical fact tables
        """
        default_metrics = [
            {
                "metric_name": "Total_Revenue",
                "business_name": "Total Revenue",
                "business_definition": "Sum of all revenue across entities and time periods",
                "sql_expression": "SUM(value)",
                "filters_json": {"scenario": "Actual", "kpi_name": "Revenue"},
                "grain": "monthly",
                "category": "Finance",
                "unit": "USD",
                "owner": "Finance Team",
                "aliases": ["revenue", "sales", "total sales"]
            },
            {
                "metric_name": "Total_Cost",
                "business_name": "Total Cost",
                "business_definition": "Sum of all costs across entities and time periods",
                "sql_expression": "SUM(value)",
                "filters_json": {"scenario": "Actual", "kpi_name": "Cost"},
                "grain": "monthly",
                "category": "Finance",
                "unit": "USD",
                "owner": "Finance Team",
                "aliases": ["cost", "expenses", "total cost"]
            },
            {
                "metric_name": "Net_Profit",
                "business_name": "Net Profit",
                "business_definition": "Revenue minus costs",
                "sql_expression": "SUM(CASE WHEN kpi_name = 'Revenue' THEN value ELSE -value END)",
                "filters_json": {"scenario": "Actual"},
                "grain": "monthly",
                "category": "Finance",
                "unit": "USD",
                "owner": "Finance Team",
                "aliases": ["profit", "net income", "bottom line"]
            },
            {
                "metric_name": "Budget_vs_Actual_Revenue",
                "business_name": "Budget vs Actual (Revenue)",
                "business_definition": "Comparison of actual revenue against budgeted revenue",
                "sql_expression": "SUM(value)",
                "filters_json": {"kpi_name": "Revenue"},
                "grain": "monthly",
                "category": "Finance",
                "unit": "USD",
                "owner": "Finance Team",
                "aliases": ["revenue variance", "budget variance"]
            },
            {
                "metric_name": "Total_Headcount",
                "business_name": "Total Headcount",
                "business_definition": "Total number of employees across all departments",
                "sql_expression": "SUM(value)",
                "filters_json": {"scenario": "Actual", "kpi_name": "Headcount"},
                "grain": "monthly",
                "category": "HR",
                "unit": "employees",
                "owner": "HR Team",
                "aliases": ["headcount", "employees", "workforce"]
            }
        ]
        
        for metric_data in default_metrics:
            self.create_or_update_metric(**metric_data)
        
        print(f"✅ Initialized {len(default_metrics)} default metrics")
    
    def refresh_cache(self):
        """
        Load all metrics into in-memory cache for fast lookups
        
        Called on initialization and after metric updates
        """
        metrics = self.get_all_metrics()
        self._metric_cache = {m.metric_name: m for m in metrics}
        print(f"📚 Cached {len(self._metric_cache)} metrics")
    
    def get_cached_metric(self, metric_name: str) -> Optional[MetricDefinition]:
        """
        Get metric from cache (fast path)
        
        Falls back to database if not in cache
        """
        if metric_name in self._metric_cache:
            return self._metric_cache[metric_name]
        
        # Cache miss - try database
        metric = self.get_metric_by_name(metric_name)
        if metric:
            self._metric_cache[metric_name] = metric
        return metric
