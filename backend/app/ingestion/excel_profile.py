"""
Excel File Profiling
Deep analysis of Excel structure, data types, patterns
"""
from typing import Dict, List, Tuple
import pandas as pd
import openpyxl
from pathlib import Path
import hashlib
import re
from sqlalchemy.orm import Session

from app.db.models import SheetCatalog, FileCatalog, SheetType, IngestionStatus


class ExcelProfiler:
    """
    Profile Excel files to understand their structure and content
    """
    
    # Month patterns for pivot detection
    MONTH_PATTERNS = [
        # Full names
        ['january', 'february', 'march', 'april', 'may', 'june', 
         'july', 'august', 'september', 'october', 'november', 'december'],
        # Short names
        ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 
         'jul', 'aug', 'sep', 'oct', 'nov', 'dec'],
        # Numeric
        ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12'],
        # Month codes
        ['m1', 'm2', 'm3', 'm4', 'm5', 'm6', 
         'm7', 'm8', 'm9', 'm10', 'm11', 'm12']
    ]
    
    def profile_sheet(self, sheet_id: int, db: Session) -> Dict:
        """
        Profile a single Excel sheet
        
        Workflow:
        1. Read first 50-100 rows
        2. Infer column names and types
        3. Detect patterns (pivot vs transactional)
        4. Classify sheet_type
        5. Update database
        
        Args:
            sheet_id: Database ID of sheet
            db: Database session
        
        Returns:
            Profile data dict
        """
        sheet_record = db.query(SheetCatalog).filter(SheetCatalog.id == sheet_id).first()
        if not sheet_record:
            raise ValueError(f"Sheet {sheet_id} not found")
        
        file_record = db.query(FileCatalog).filter(FileCatalog.id == sheet_record.file_id).first()
        
        try:
            # Read sheet with pandas (first 100 rows for profiling)
            file_path = file_record.file_path
            df = pd.read_excel(
                file_path, 
                sheet_name=sheet_record.sheet_name,
                nrows=100,
                engine='openpyxl'
            )
            
            # Extract column metadata
            column_metadata = self._analyze_columns(df)
            
            # Detect patterns and classify
            detected_patterns = self._detect_patterns(df, column_metadata)
            sheet_type = self._classify_sheet_type(detected_patterns, column_metadata)
            
            # Update database
            sheet_record.column_metadata = column_metadata
            sheet_record.detected_patterns = detected_patterns
            sheet_record.sheet_type = sheet_type
            sheet_record.profile_status = IngestionStatus.COMPLETED
            
            db.commit()
            
            print(f"✅ Profiled: {sheet_record.sheet_name} → {sheet_type.value}")
            
            return {
                'sheet_id': sheet_id,
                'sheet_type': sheet_type.value,
                'columns': len(column_metadata),
                'patterns': detected_patterns
            }
            
        except Exception as e:
            sheet_record.profile_status = IngestionStatus.FAILED
            sheet_record.processing_error = str(e)
            db.commit()
            print(f"❌ Error profiling {sheet_record.sheet_name}: {str(e)}")
            return None
    
    def _analyze_columns(self, df: pd.DataFrame) -> Dict[str, Dict]:
        """
        Analyze columns: names, types, null percentages
        
        Returns:
            {
                'column_name': {
                    'dtype': str,
                    'null_pct': float,
                    'unique_count': int,
                    'sample_values': list
                }
            }
        """
        column_metadata = {}
        
        for col in df.columns:
            col_data = df[col]
            
            # Determine data type
            if pd.api.types.is_numeric_dtype(col_data):
                dtype = 'numeric'
            elif pd.api.types.is_datetime64_any_dtype(col_data):
                dtype = 'date'
            else:
                dtype = 'text'
            
            # Statistics
            null_pct = (col_data.isnull().sum() / len(col_data)) * 100
            unique_count = col_data.nunique()
            
            # Sample values (first 3 non-null)
            sample_values = col_data.dropna().head(3).tolist()
            
            column_metadata[str(col)] = {
                'dtype': dtype,
                'null_pct': round(null_pct, 2),
                'unique_count': unique_count,
                'sample_values': [str(v) for v in sample_values]
            }
        
        return column_metadata
    
    def _detect_patterns(self, df: pd.DataFrame, column_metadata: Dict) -> Dict:
        """
        Detect common patterns in sheet structure
        
        Patterns:
        1. Monthly pivot: Columns like Jan, Feb, Mar... (or 1,2,3... or M1,M2,M3...)
        2. Transactional: Columns like Date, Entity, KPI, Value
        3. Hierarchical: Parent-child relationships
        
        Returns:
            {
                'has_month_columns': bool,
                'month_columns': list,
                'has_date_column': bool,
                'has_entity_column': bool,
                'has_kpi_column': bool,
                'has_value_column': bool,
                'has_scenario_column': bool
            }
        """
        patterns = {
            'has_month_columns': False,
            'month_columns': [],
            'has_date_column': False,
            'has_entity_column': False,
            'has_kpi_column': False,
            'has_value_column': False,
            'has_scenario_column': False
        }
        
        columns = [str(col).lower().strip() for col in df.columns]
        
        # 1. Check for month columns (PIVOT pattern)
        # Example: "KPI | Scenario | Entity | Jan | Feb | Mar | ... | Dec"
        month_cols = self._find_month_columns(columns)
        if month_cols and len(month_cols) >= 6:  # At least 6 months
            patterns['has_month_columns'] = True
            patterns['month_columns'] = month_cols
        
        # 2. Check for common column names (TRANSACTIONAL pattern)
        # Example: "Date | Entity | KPI | Scenario | Value | Currency"
        
        # Date column
        date_keywords = ['date', 'period', 'time', 'month', 'year']
        if any(keyword in col for col in columns for keyword in date_keywords):
            patterns['has_date_column'] = True
        
        # Entity column
        entity_keywords = ['entity', 'department', 'dept', 'division', 'product', 'region', 'location']
        if any(keyword in col for col in columns for keyword in entity_keywords):
            patterns['has_entity_column'] = True
        
        # KPI column
        kpi_keywords = ['kpi', 'metric', 'measure', 'account', 'gl', 'category']
        if any(keyword in col for col in columns for keyword in kpi_keywords):
            patterns['has_kpi_column'] = True
        
        # Value column
        value_keywords = ['value', 'amount', 'total', 'sum', 'count', 'volume']
        if any(keyword in col for col in columns for keyword in value_keywords):
            patterns['has_value_column'] = True
        
        # Scenario column
        scenario_keywords = ['scenario', 'type', 'version', 'plan', 'actual', 'budget', 'forecast']
        if any(keyword in col for col in columns for keyword in scenario_keywords):
            patterns['has_scenario_column'] = True
        
        return patterns
    
    def _find_month_columns(self, columns: List[str]) -> List[str]:
        """
        Find columns that represent months
        
        Examples:
        - ['Jan', 'Feb', 'Mar', ...]
        - ['January', 'February', ...]
        - ['M1', 'M2', 'M3', ...]
        - ['1', '2', '3', ...] (if other context suggests months)
        
        Returns:
            List of column names that are months
        """
        month_cols = []
        
        # Try each month pattern
        for pattern in self.MONTH_PATTERNS:
            matches = []
            for col in columns:
                for month in pattern:
                    if month == col or col.startswith(month):
                        matches.append(col)
                        break
            
            # If we found at least 6 consecutive months, it's likely a pivot
            if len(matches) >= 6:
                return matches
        
        return []
    
    def _classify_sheet_type(self, patterns: Dict, column_metadata: Dict) -> SheetType:
        """
        Classify sheet type based on detected patterns
        
        Logic:
        1. If has_month_columns → FINANCE_MONTHLY_PIVOT
        2. If has (date + kpi + value) → FINANCE_TRANSACTIONAL
        3. If has headcount/employee keywords → HR_HEADCOUNT
        4. If has volume/throughput keywords → OPS_VOLUME
        5. Otherwise → UNKNOWN
        
        Args:
            patterns: Detected patterns dict
            column_metadata: Column analysis dict
        
        Returns:
            SheetType enum value
        """
        # Rule 1: Monthly Pivot
        if patterns['has_month_columns']:
            return SheetType.FINANCE_MONTHLY_PIVOT
        
        # Rule 2: Transactional (has date, KPI, value)
        if (patterns['has_date_column'] and 
            patterns['has_kpi_column'] and 
            patterns['has_value_column']):
            return SheetType.FINANCE_TRANSACTIONAL
        
        # Rule 3: HR Headcount
        columns_str = ' '.join(column_metadata.keys()).lower()
        if any(keyword in columns_str for keyword in ['headcount', 'employee', 'staff', 'fte', 'hc']):
            return SheetType.HR_HEADCOUNT
        
        # Rule 4: Operations Volume
        if any(keyword in columns_str for keyword in ['volume', 'throughput', 'capacity', 'orders', 'shipments']):
            return SheetType.OPS_VOLUME
        
        # Default
        return SheetType.UNKNOWN
    
    def generate_schema_fingerprint(self, column_metadata: Dict) -> str:
        """
        Generate hash fingerprint of sheet structure
        
        Used to:
        - Group similar sheets across different files
        - Detect schema changes over time
        
        Args:
            column_metadata: Column analysis dict
        
        Returns:
            MD5 hash of schema
        """
        # Create canonical representation
        columns_sorted = sorted(column_metadata.keys())
        schema_str = '|'.join([
            f"{col}:{column_metadata[col]['dtype']}" 
            for col in columns_sorted
        ])
        
        # Hash it
        return hashlib.md5(schema_str.encode()).hexdigest()
    
    def detect_relationships(self, profiles: List[Dict]) -> List[Dict]:
        """
        Detect potential foreign key relationships between sheets
        
        Look for:
        - Common column names
        - Value overlaps (entity codes, product IDs, etc.)
        
        Args:
            profiles: List of sheet profile dicts
        
        Returns:
            List of relationship dicts
        """
        relationships = []
        
        # TODO: Implement relationship detection
        # This would compare column names and values across sheets
        # to find potential joins
        
        return relationships
    
    def profile_all_pending(self, db: Session) -> Dict[str, int]:
        """
        Profile all sheets with PENDING status
        
        Returns:
            Stats dict
        """
        from app.ingestion.excel_catalog import ExcelCatalog
        catalog = ExcelCatalog()
        
        pending_sheets = catalog.get_pending_sheets(db)
        stats = {
            'total': len(pending_sheets),
            'completed': 0,
            'failed': 0,
            'by_type': {}
        }
        
        for sheet in pending_sheets:
            result = self.profile_sheet(sheet.id, db)
            if result:
                stats['completed'] += 1
                sheet_type = result['sheet_type']
                stats['by_type'][sheet_type] = stats['by_type'].get(sheet_type, 0) + 1
            else:
                stats['failed'] += 1
        
        return stats
