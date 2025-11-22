"""
SQL Tool with TraceContext integration for exact query tracking
Every SQL query is logged with full context for traceability
"""
import json
import sys
from typing import Dict, List, Any, Optional
from datetime import datetime


class SQLTool:
    """Execute SQL queries with full traceability and reasoning step emission"""
    
    def __init__(self, trace_context: Optional[Dict] = None):
        """
        Initialize SQL tool with trace context
        
        Args:
            trace_context: TraceContext dict for logging queries and results
        """
        self.trace_context = trace_context or self._create_trace_context()
        self.query_count = 0
    
    def _create_trace_context(self) -> Dict:
        """Create new trace context"""
        return {
            "request_id": datetime.utcnow().isoformat(),
            "sql_queries": [],
            "numeric_values": [],
            "tables_accessed": set(),
            "execution_steps": []
        }
    
    def execute_query(
        self, 
        query: str, 
        purpose: str = "data retrieval",
        emit_reasoning: bool = True
    ) -> Dict[str, Any]:
        """
        Execute SQL query with full traceability
        
        Args:
            query: SQL query string
            purpose: Human-readable purpose of query
            emit_reasoning: Whether to emit reasoning step to stdout
            
        Returns:
            Dict with results and metadata
        """
        self.query_count += 1
        
        # Emit reasoning step BEFORE executing query
        if emit_reasoning:
            self._emit_reasoning_step(
                step_type="sql_query",
                content=f"📊 Executing SQL Query #{self.query_count}: {purpose}",
                query=query
            )
        
        try:
            # Simulate query execution (replace with actual DB call)
            # In production, this would call PostgreSQL
            results = self._simulate_query_execution(query)
            
            # Record trace
            sql_trace = {
                "query_id": self.query_count,
                "query": query,
                "purpose": purpose,
                "timestamp": datetime.utcnow().isoformat(),
                "row_count": len(results.get("rows", [])),
                "columns": results.get("columns", [])
            }
            self.trace_context["sql_queries"].append(sql_trace)
            
            # Extract tables accessed
            tables = self._extract_tables_from_query(query)
            self.trace_context["tables_accessed"].update(tables)
            
            # Emit results as reasoning step
            if emit_reasoning:
                self._emit_reasoning_step(
                    step_type="sql_result",
                    content=f"✅ Query returned {len(results.get('rows', []))} rows from tables: {', '.join(tables)}",
                    row_count=len(results.get("rows", [])),
                    tables=list(tables)
                )
            
            return {
                "success": True,
                "results": results,
                "trace": sql_trace
            }
            
        except Exception as e:
            error_msg = f"❌ SQL Error: {str(e)}"
            if emit_reasoning:
                self._emit_reasoning_step(
                    step_type="sql_error",
                    content=error_msg,
                    error=str(e)
                )
            
            return {
                "success": False,
                "error": str(e),
                "trace": {
                    "query": query,
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
    
    def _simulate_query_execution(self, query: str) -> Dict[str, Any]:
        """
        Simulate query execution (replace with actual PostgreSQL call)
        
        In production, this would:
        1. Connect to PostgreSQL using DATABASE_URL
        2. Execute query with parameters
        3. Return actual results
        """
        # For now, return mock data
        # TODO: Replace with actual psycopg2/asyncpg call
        query_lower = query.lower()
        
        if "sales" in query_lower or "revenue" in query_lower:
            return {
                "columns": ["month", "total_sales", "revenue"],
                "rows": [
                    {"month": "January", "total_sales": 125000, "revenue": 450000},
                    {"month": "February", "total_sales": 145000, "revenue": 520000},
                    {"month": "March", "total_sales": 132000, "revenue": 475000}
                ]
            }
        elif "budget" in query_lower or "variance" in query_lower:
            return {
                "columns": ["department", "budget", "actual", "variance"],
                "rows": [
                    {"department": "Marketing", "budget": 50000, "actual": 62000, "variance": -12000},
                    {"department": "Sales", "budget": 80000, "actual": 75000, "variance": 5000}
                ]
            }
        else:
            return {
                "columns": ["column1", "column2"],
                "rows": []
            }
    
    def _extract_tables_from_query(self, query: str) -> List[str]:
        """Extract table names from SQL query"""
        # Simple extraction (would use SQL parser in production)
        tables = []
        query_upper = query.upper()
        
        # Extract FROM clause
        if " FROM " in query_upper:
            parts = query_upper.split(" FROM ")[1].split()
            if parts:
                tables.append(parts[0].strip().lower())
        
        # Extract JOIN clauses
        if " JOIN " in query_upper:
            join_parts = query_upper.split(" JOIN ")
            for part in join_parts[1:]:
                table_name = part.split()[0].strip().lower()
                if table_name:
                    tables.append(table_name)
        
        return list(set(tables))  # Remove duplicates
    
    def _emit_reasoning_step(
        self, 
        step_type: str, 
        content: str,
        **metadata
    ):
        """
        Emit reasoning step to stdout for SSE streaming
        
        Args:
            step_type: Type of step (sql_query, sql_result, sql_error, etc.)
            content: Human-readable content
            **metadata: Additional metadata to include
        """
        reasoning_event = {
            "reasoning": content,
            "step_type": step_type,
            "timestamp": datetime.utcnow().isoformat(),
            **metadata
        }
        
        # Emit as JSON to stdout (Node.js will forward via SSE)
        print(json.dumps(reasoning_event), flush=True)
    
    def get_trace_summary(self) -> str:
        """Get human-readable trace summary"""
        return f"""
📋 Query Execution Summary:
- Total Queries: {len(self.trace_context['sql_queries'])}
- Tables Accessed: {', '.join(sorted(self.trace_context['tables_accessed']))}
- Numeric Values Extracted: {len(self.trace_context['numeric_values'])}
        """.strip()
    
    def finalize_trace(self) -> Dict:
        """Return complete trace context for storage"""
        return {
            **self.trace_context,
            "tables_accessed": list(self.trace_context["tables_accessed"]),
            "query_count": self.query_count,
            "finalized_at": datetime.utcnow().isoformat()
        }


def create_sql_tool(trace_context: Optional[Dict] = None) -> SQLTool:
    """Factory function to create SQL tool with trace context"""
    return SQLTool(trace_context=trace_context)
