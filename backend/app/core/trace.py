"""
Trace Context for Full Query Traceability
Every numeric answer must include full trace of how it was derived
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from datetime import datetime


class SQLTrace(BaseModel):
    """
    Trace of a single SQL query execution
    """
    query: str
    tables: List[str]
    filters: Dict[str, Any]
    parameters: Dict[str, Any]
    row_count: int
    execution_time_ms: float
    timestamp: datetime = datetime.now()


class NumericValue(BaseModel):
    """
    A single numeric value with provenance
    """
    value: float
    label: str  # "Revenue", "Cost", etc.
    source_table: str
    filters_applied: Dict[str, Any]
    aggregation: str  # "SUM", "AVG", "COUNT", etc.
    sql_trace_id: Optional[int] = None


class TraceContext(BaseModel):
    """
    Complete trace context for a response
    
    This object flows through the entire pipeline and accumulates
    all SQL queries, numeric values, and metadata used to generate
    the final answer.
    
    CEO Safety Guarantee:
    - Every number in the response must have a corresponding NumericValue
    - Every NumericValue must reference a SQL query in sql_traces
    - No fabricated numbers allowed
    """
    # SQL execution traces
    sql_traces: List[SQLTrace] = []
    
    # All numeric values used
    numeric_values: List[NumericValue] = []
    
    # Metadata
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    intent: Optional[str] = None
    metrics_resolved: List[str] = []
    
    # Data quality
    data_completeness: float = 1.0  # 0.0-1.0, lower if data missing
    warnings: List[str] = []
    errors: List[str] = []
    
    # Timestamps
    started_at: datetime = datetime.now()
    completed_at: Optional[datetime] = None
    
    def add_sql_trace(
        self,
        query: str,
        tables: List[str],
        filters: Dict[str, Any],
        parameters: Dict[str, Any],
        row_count: int,
        execution_time_ms: float
    ) -> int:
        """
        Add a SQL trace and return its ID
        """
        trace = SQLTrace(
            query=query,
            tables=tables,
            filters=filters,
            parameters=parameters,
            row_count=row_count,
            execution_time_ms=execution_time_ms
        )
        self.sql_traces.append(trace)
        return len(self.sql_traces) - 1
    
    def add_numeric_value(
        self,
        value: float,
        label: str,
        source_table: str,
        filters_applied: Dict[str, Any],
        aggregation: str,
        sql_trace_id: Optional[int] = None
    ):
        """
        Add a numeric value with provenance
        """
        numeric = NumericValue(
            value=value,
            label=label,
            source_table=source_table,
            filters_applied=filters_applied,
            aggregation=aggregation,
            sql_trace_id=sql_trace_id
        )
        self.numeric_values.append(numeric)
    
    def add_warning(self, message: str):
        """Add a data quality warning"""
        self.warnings.append(message)
        self.data_completeness = max(0.0, self.data_completeness - 0.1)
    
    def add_error(self, message: str):
        """Add an error"""
        self.errors.append(message)
        self.data_completeness = max(0.0, self.data_completeness - 0.2)
    
    def finalize(self):
        """Mark trace as complete"""
        self.completed_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert to dictionary for JSON serialization
        """
        return {
            "sql_traces": [
                {
                    "query": t.query,
                    "tables": t.tables,
                    "filters": t.filters,
                    "parameters": t.parameters,
                    "row_count": t.row_count,
                    "execution_time_ms": t.execution_time_ms,
                    "timestamp": t.timestamp.isoformat()
                }
                for t in self.sql_traces
            ],
            "numeric_values": [
                {
                    "value": n.value,
                    "label": n.label,
                    "source_table": n.source_table,
                    "filters_applied": n.filters_applied,
                    "aggregation": n.aggregation,
                    "sql_trace_id": n.sql_trace_id
                }
                for n in self.numeric_values
            ],
            "session_id": self.session_id,
            "user_id": self.user_id,
            "intent": self.intent,
            "metrics_resolved": self.metrics_resolved,
            "data_completeness": self.data_completeness,
            "warnings": self.warnings,
            "errors": self.errors,
            "started_at": self.started_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }
