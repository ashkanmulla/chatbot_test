"""
Excel to Canonical Mappings
Map Excel sheet columns to canonical schema
"""
from typing import Dict, List, Optional
from dataclasses import dataclass
from app.db.models import SheetType


@dataclass
class ColumnMapping:
    """
    Maps a source column to a target field
    """
    source_column: str  # Excel column name
    target_field: str   # Canonical table field name
    transform: Optional[str] = None  # Optional transformation function name


@dataclass
class SheetMappingConfig:
    """
    Configuration for mapping a sheet type to canonical table
    """
    sheet_type: SheetType
    target_table: str  # Name of fact table
    expected_columns: List[str]  # Expected Excel columns
    required_columns: List[str]  # Columns that must be present
    column_mappings: List[ColumnMapping]
    is_pivot: bool = False  # True for monthly pivot sheets
    month_columns: Optional[List[str]] = None  # For pivot sheets


# ============================================================================
# FINANCE MONTHLY PIVOT
# ============================================================================
# Example Excel structure:
# | KPI         | Scenario | Entity    | Jan    | Feb    | Mar    | ... | Dec    |
# |-------------|----------|-----------|--------|--------|--------|-----|--------|
# | Revenue     | Actual   | Sales     | 100000 | 105000 | 110000 | ... | 150000 |
# | Revenue     | Budget   | Sales     | 95000  | 100000 | 105000 | ... | 140000 |
# | Cost        | Actual   | Marketing | 20000  | 21000  | 22000  | ... | 30000  |
#
# Transformation:
# Each row becomes 12 records in FactFinanceKPI (one per month)
# Row 1 → {entity: "Sales", kpi_name: "Revenue", scenario: "Actual", month: 1, value: 100000}
#      → {entity: "Sales", kpi_name: "Revenue", scenario: "Actual", month: 2, value: 105000}
#      → ...

FINANCE_MONTHLY_PIVOT_CONFIG = SheetMappingConfig(
    sheet_type=SheetType.FINANCE_MONTHLY_PIVOT,
    target_table="fact_finance_kpi",
    expected_columns=["KPI", "Scenario", "Entity", "Jan", "Feb", "Mar", "Apr", "May", "Jun", 
                      "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    required_columns=["KPI", "Entity"],
    column_mappings=[
        ColumnMapping("KPI", "kpi_name"),
        ColumnMapping("Scenario", "scenario"),
        ColumnMapping("Entity", "entity"),
        # Month columns will be unpivoted
    ],
    is_pivot=True,
    month_columns=["Jan", "Feb", "Mar", "Apr", "May", "Jun", 
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
)


# ============================================================================
# FINANCE TRANSACTIONAL
# ============================================================================
# Example Excel structure:
# | Date       | Entity    | KPI      | Scenario | Value  | Currency |
# |------------|-----------|----------|----------|--------|----------|
# | 2024-01-15 | Sales     | Revenue  | Actual   | 100000 | USD      |
# | 2024-01-15 | Marketing | Cost     | Actual   | 20000  | USD      |
# | 2024-02-15 | Sales     | Revenue  | Budget   | 95000  | USD      |
#
# Transformation:
# Each row becomes 1 record in FactFinanceKPI
# Row 1 → {entity: "Sales", kpi_name: "Revenue", scenario: "Actual", 
#          year: 2024, month: 1, value: 100000, currency: "USD"}

FINANCE_TRANSACTIONAL_CONFIG = SheetMappingConfig(
    sheet_type=SheetType.FINANCE_TRANSACTIONAL,
    target_table="fact_finance_kpi",
    expected_columns=["Date", "Entity", "KPI", "Scenario", "Value", "Currency"],
    required_columns=["Date", "Entity", "KPI", "Value"],
    column_mappings=[
        ColumnMapping("Entity", "entity"),
        ColumnMapping("KPI", "kpi_name"),
        ColumnMapping("Scenario", "scenario"),
        ColumnMapping("Date", "date", transform="extract_year_month"),
        ColumnMapping("Value", "value"),
        ColumnMapping("Currency", "currency"),
    ],
    is_pivot=False
)


# ============================================================================
# HR HEADCOUNT
# ============================================================================
# Example Excel structure:
# | Department | Month      | Headcount | FTE  |
# |------------|------------|-----------|------|
# | Sales      | 2024-01-01 | 50        | 48.5 |
# | Marketing  | 2024-01-01 | 20        | 19.0 |
#
# Transformation:
# Each row becomes 1-2 records in FactHRKPI (one per metric)

HR_HEADCOUNT_CONFIG = SheetMappingConfig(
    sheet_type=SheetType.HR_HEADCOUNT,
    target_table="fact_hr_kpi",
    expected_columns=["Department", "Month", "Headcount", "FTE"],
    required_columns=["Department", "Month"],
    column_mappings=[
        ColumnMapping("Department", "entity"),
        ColumnMapping("Month", "date", transform="extract_year_month"),
        # Headcount and FTE will be unpivoted into separate rows
    ],
    is_pivot=False  # Could be pivot if months are columns
)


# ============================================================================
# OPERATIONS VOLUME
# ============================================================================
# Example Excel structure:
# | Location | KPI        | Month      | Volume | Unit  |
# |----------|------------|------------|--------|-------|
# | Warehouse| Orders     | 2024-01-01 | 5000   | count |
# | Warehouse| Shipments  | 2024-01-01 | 4800   | count |

OPS_VOLUME_CONFIG = SheetMappingConfig(
    sheet_type=SheetType.OPS_VOLUME,
    target_table="fact_ops_kpi",
    expected_columns=["Location", "KPI", "Month", "Volume", "Unit"],
    required_columns=["Location", "KPI", "Month", "Volume"],
    column_mappings=[
        ColumnMapping("Location", "entity"),
        ColumnMapping("KPI", "kpi_name"),
        ColumnMapping("Month", "date", transform="extract_year_month"),
        ColumnMapping("Volume", "value"),
        ColumnMapping("Unit", "unit"),
    ],
    is_pivot=False
)


# ============================================================================
# MAPPING REGISTRY
# ============================================================================

MAPPING_CONFIGS: Dict[SheetType, SheetMappingConfig] = {
    SheetType.FINANCE_MONTHLY_PIVOT: FINANCE_MONTHLY_PIVOT_CONFIG,
    SheetType.FINANCE_TRANSACTIONAL: FINANCE_TRANSACTIONAL_CONFIG,
    SheetType.HR_HEADCOUNT: HR_HEADCOUNT_CONFIG,
    SheetType.OPS_VOLUME: OPS_VOLUME_CONFIG,
}


def get_mapping_config(sheet_type: SheetType) -> Optional[SheetMappingConfig]:
    """
    Get mapping configuration for a sheet type
    
    Args:
        sheet_type: SheetType enum value
    
    Returns:
        SheetMappingConfig or None if not configured
    """
    return MAPPING_CONFIGS.get(sheet_type)


def validate_columns(df_columns: List[str], config: SheetMappingConfig) -> tuple[bool, List[str]]:
    """
    Validate that DataFrame has required columns
    
    Args:
        df_columns: List of actual column names in DataFrame
        config: Mapping configuration
    
    Returns:
        (is_valid, list_of_missing_columns)
    """
    df_columns_lower = [col.lower().strip() for col in df_columns]
    required_lower = [col.lower() for col in config.required_columns]
    
    missing = []
    for required_col in config.required_columns:
        # Fuzzy match (case-insensitive, strip whitespace)
        if required_col.lower() not in df_columns_lower:
            missing.append(required_col)
    
    return (len(missing) == 0, missing)


# ============================================================================
# AUTO-MAPPING USING LLM (Future Enhancement)
# ============================================================================

def auto_suggest_mapping_llm(df_columns: List[str], target_schema: Dict) -> Dict[str, str]:
    """
    Use LLM to suggest column mappings
    
    This would use Ollama to semantically match Excel columns to canonical fields
    
    Example:
        Excel: ["Dept", "GL Account", "Jan Actual"]
        Canonical: ["entity", "kpi_name", "value"]
        LLM suggests: {"Dept": "entity", "GL Account": "kpi_name"}
    
    TODO: Implement using Ollama
    """
    # Future: Use embeddings + LLM to suggest mappings
    raise NotImplementedError("Auto-mapping with LLM not yet implemented")
