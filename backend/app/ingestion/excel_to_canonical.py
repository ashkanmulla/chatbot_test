"""
Excel to Canonical Transformation
Transform Excel data into canonical tables in database
"""
from typing import Dict, Optional, List
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
import calendar

from app.db.models import (
    SheetCatalog, FileCatalog, FactFinanceKPI, FactOpsKPI, FactHRKPI,
    LoadBatch, LoadStatus, SheetType, IngestionStatus
)
from app.ingestion.excel_mappings import get_mapping_config, validate_columns


class CanonicalTransformer:
    """
    Transform Excel data into canonical format and load to database
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def load_sheet_to_canonical(
        self, 
        sheet_id: int, 
        year_hint: Optional[int] = None
    ) -> Optional[int]:
        """
        Load sheet data into canonical table
        
        Workflow:
        1. Fetch sheet_catalog row
        2. Use sheet_type to pick mapping config
        3. Read sheet with pandas
        4. Transform rows into canonical records
        5. Insert in one transaction using load_batch_id
        6. Set load_status = 'DRAFT'
        7. Update ingestion_status
        
        Args:
            sheet_id: Database ID of sheet
            year_hint: Optional year for sheets without explicit dates
        
        Returns:
            Number of rows loaded (or None if failed)
        """
        sheet_record = self.db.query(SheetCatalog).filter(SheetCatalog.id == sheet_id).first()
        if not sheet_record:
            raise ValueError(f"Sheet {sheet_id} not found")
        
        file_record = self.db.query(FileCatalog).filter(FileCatalog.id == sheet_record.file_id).first()
        
        try:
            # 1. Get mapping config
            config = get_mapping_config(sheet_record.sheet_type)
            if not config:
                print(f"⚠️  No mapping config for sheet type: {sheet_record.sheet_type.value}")
                return None
            
            # 2. Read Excel sheet
            df = pd.read_excel(
                file_record.file_path,
                sheet_name=sheet_record.sheet_name,
                engine='openpyxl'
            )
            
            # 3. Validate columns
            is_valid, missing_cols = validate_columns(df.columns.tolist(), config)
            if not is_valid:
                raise ValueError(f"Missing required columns: {missing_cols}")
            
            # 4. Create load batch
            batch = LoadBatch(
                batch_name=f"{file_record.file_name}::{sheet_record.sheet_name}",
                sheet_id=sheet_id,
                load_status=LoadStatus.DRAFT
            )
            self.db.add(batch)
            self.db.flush()  # Get batch ID
            
            # 5. Transform and load based on sheet type
            if config.is_pivot:
                rows_loaded = self._load_pivot_sheet(
                    df, config, sheet_id, file_record.id, batch.id, year_hint
                )
            else:
                rows_loaded = self._load_transactional_sheet(
                    df, config, sheet_id, file_record.id, batch.id
                )
            
            # 6. Update batch stats
            batch.records_loaded = rows_loaded
            batch.completed_at = datetime.now()
            
            # 7. Mark sheet as processed (don't change profile_status - keep it as COMPLETED from profiling)
            # Track that ETL has been done via processed_at timestamp
            sheet_record.processed_at = datetime.now()
            
            self.db.commit()
            
            print(f"✅ Loaded: {sheet_record.sheet_name} → {rows_loaded} rows")
            return rows_loaded
            
        except Exception as e:
            self.db.rollback()
            # Mark as failed but DON'T set processed_at (allows retry)
            sheet_record.processing_error = str(e)
            self.db.commit()
            print(f"❌ Error loading {sheet_record.sheet_name}: {str(e)}")
            return None
    
    def _load_pivot_sheet(
        self,
        df: pd.DataFrame,
        config,
        sheet_id: int,
        file_id: int,
        batch_id: int,
        year_hint: Optional[int]
    ) -> int:
        """
        Load monthly pivot sheet
        
        Each row becomes 12 records (one per month)
        
        Example:
            Input: | KPI | Entity | Jan | Feb | Mar |
                   | Revenue | Sales | 100 | 105 | 110 |
            
            Output: 3 rows in fact_finance_kpi:
                {kpi_name: "Revenue", entity: "Sales", year: 2024, month: 1, value: 100}
                {kpi_name: "Revenue", entity: "Sales", year: 2024, month: 2, value: 105}
                {kpi_name: "Revenue", entity: "Sales", year: 2024, month: 3, value: 110}
        """
        rows_loaded = 0
        
        # Derive year from DataFrame or use year_hint (required for pivot sheets)
        df_columns = df.columns.tolist()
        year = None
        
        # Try to find a year column (flexible matching)
        if len(df) > 0:
            year_col_name = None
            year_patterns = ['year', 'fiscal year', 'fy', 'yr', 'periodo']  # Support multiple languages/formats
            
            for col in df_columns:
                col_lower = col.lower().strip()
                # Check exact match
                if col_lower in year_patterns:
                    year_col_name = col
                    break
                # Check if column starts with year pattern
                for pattern in year_patterns:
                    if col_lower.startswith(pattern):
                        year_col_name = col
                        break
                if year_col_name:
                    break
            
            if year_col_name and year_col_name in df_columns:
                # Extract year from first row
                year_val = df[year_col_name].iloc[0]
                if not pd.isna(year_val):
                    try:
                        year = int(year_val)
                    except (ValueError, TypeError):
                        pass
        
        # Fall back to year_hint if year column not found or invalid
        if not year:
            year = year_hint or datetime.now().year
        
        if not year:
            raise ValueError("Year is required for pivot sheets. Use --year flag or add a Year column.")
        
        # Find actual month columns in DataFrame
        df_columns = df.columns.tolist()
        month_col_mapping = self._map_month_columns(df_columns, config.month_columns)
        
        for idx, row in df.iterrows():
            # Extract dimension values
            kpi_name = self._get_column_value(row, "KPI", df_columns)
            entity = self._get_column_value(row, "Entity", df_columns)
            scenario = self._get_column_value(row, "Scenario", df_columns) or "Actual"
            
            if not kpi_name or not entity:
                continue  # Skip incomplete rows
            
            # Unpivot month columns
            for month_num, month_col in month_col_mapping.items():
                if month_col in df_columns:
                    value = row[month_col]
                    
                    # Skip null/empty values
                    if pd.isna(value) or value == '':
                        continue
                    
                    # Convert to Decimal with proper precision (Numeric(20,2) requires 2 decimal places)
                    try:
                        value_decimal = self._to_decimal(value)
                    except (ValueError, TypeError):
                        continue
                    
                    # Insert into fact table
                    fact = FactFinanceKPI(
                        entity=str(entity),
                        kpi_name=str(kpi_name),
                        scenario=str(scenario),
                        year=year,
                        month=month_num,
                        value=value_decimal,
                        currency="USD",  # Default, could be from column
                        source_file_id=file_id,
                        source_sheet_id=sheet_id,
                        load_batch_id=batch_id,
                        load_status=LoadStatus.DRAFT
                    )
                    self.db.add(fact)
                    rows_loaded += 1
        
        return rows_loaded
    
    def _load_transactional_sheet(
        self,
        df: pd.DataFrame,
        config,
        sheet_id: int,
        file_id: int,
        batch_id: int
    ) -> int:
        """
        Load transactional sheet
        
        Each row becomes 1 record in fact table
        """
        rows_loaded = 0
        df_columns = df.columns.tolist()
        
        for idx, row in df.iterrows():
            # Extract dimension values
            entity = self._get_column_value(row, "Entity", df_columns)
            kpi_name = self._get_column_value(row, "KPI", df_columns)
            value = self._get_column_value(row, "Value", df_columns)
            
            if not entity or not kpi_name or pd.isna(value):
                continue
            
            # Extract date
            date_val = self._get_column_value(row, "Date", df_columns)
            if pd.isna(date_val):
                continue
            
            year, month = self._extract_year_month(date_val)
            if not year or not month:
                continue
            
            # Optional fields
            scenario = self._get_column_value(row, "Scenario", df_columns) or "Actual"
            currency = self._get_column_value(row, "Currency", df_columns) or "USD"
            
            # Convert value to Decimal with proper precision
            try:
                value_decimal = self._to_decimal(value)
            except (ValueError, TypeError):
                continue
            
            # Insert into appropriate fact table based on target_table
            if config.target_table == "fact_finance_kpi":
                fact = FactFinanceKPI(
                    entity=str(entity),
                    kpi_name=str(kpi_name),
                    scenario=str(scenario),
                    year=year,
                    month=month,
                    value=value_decimal,
                    currency=str(currency),
                    source_file_id=file_id,
                    source_sheet_id=sheet_id,
                    load_batch_id=batch_id,
                    load_status=LoadStatus.DRAFT
                )
            elif config.target_table == "fact_ops_kpi":
                unit = self._get_column_value(row, "Unit", df_columns) or "count"
                fact = FactOpsKPI(
                    entity=str(entity),
                    kpi_name=str(kpi_name),
                    scenario=str(scenario),
                    year=year,
                    month=month,
                    value=value_decimal,
                    unit=str(unit),
                    source_file_id=file_id,
                    source_sheet_id=sheet_id,
                    load_batch_id=batch_id,
                    load_status=LoadStatus.DRAFT
                )
            elif config.target_table == "fact_hr_kpi":
                unit = self._get_column_value(row, "Unit", df_columns) or "employees"
                fact = FactHRKPI(
                    entity=str(entity),
                    kpi_name=str(kpi_name),
                    scenario=str(scenario),
                    year=year,
                    month=month,
                    value=value_decimal,
                    unit=str(unit),
                    source_file_id=file_id,
                    source_sheet_id=sheet_id,
                    load_batch_id=batch_id,
                    load_status=LoadStatus.DRAFT
                )
            else:
                continue
            
            self.db.add(fact)
            rows_loaded += 1
        
        return rows_loaded
    
    def _map_month_columns(
        self, 
        df_columns: List[str], 
        expected_months: List[str]
    ) -> Dict[int, str]:
        """
        Map month names to month numbers
        
        Returns:
            {1: "Jan", 2: "Feb", ...}
        """
        month_mapping = {}
        
        # Normalize column names
        df_columns_lower = {col: col.lower().strip() for col in df_columns}
        
        month_names = {
            'jan': 1, 'january': 1,
            'feb': 2, 'february': 2,
            'mar': 3, 'march': 3,
            'apr': 4, 'april': 4,
            'may': 5,
            'jun': 6, 'june': 6,
            'jul': 7, 'july': 7,
            'aug': 8, 'august': 8,
            'sep': 9, 'september': 9,
            'oct': 10, 'october': 10,
            'nov': 11, 'november': 11,
            'dec': 12, 'december': 12
        }
        
        for col in df_columns:
            col_lower = col.lower().strip()
            for month_name, month_num in month_names.items():
                if month_name in col_lower:
                    month_mapping[month_num] = col
                    break
        
        return month_mapping
    
    def _get_column_value(self, row, column_name: str, df_columns: List[str]):
        """
        Get column value with fuzzy matching (case-insensitive)
        """
        # Try exact match first
        if column_name in df_columns:
            return row[column_name]
        
        # Try case-insensitive match
        column_lower = column_name.lower()
        for col in df_columns:
            if col.lower() == column_lower:
                return row[col]
        
        return None
    
    def _extract_year_month(self, date_val) -> tuple[Optional[int], Optional[int]]:
        """
        Extract year and month from various date formats
        
        Handles:
        - datetime objects
        - strings like "2024-01-15", "Jan 2024", "01/2024"
        """
        if pd.isna(date_val):
            return None, None
        
        try:
            # If already datetime
            if isinstance(date_val, datetime):
                return date_val.year, date_val.month
            
            # Try parsing as datetime
            dt = pd.to_datetime(date_val)
            return dt.year, dt.month
            
        except:
            return None, None
    
    def _to_decimal(self, value) -> Decimal:
        """
        Convert value to Decimal with proper precision for Numeric(20,2)
        
        This ensures:
        - No precision loss from float → Decimal conversion
        - Consistent 2 decimal places
        - No SQLAlchemy InvalidOperation errors
        
        Args:
            value: Numeric value (float, int, str, or Decimal)
        
        Returns:
            Decimal quantized to 2 decimal places
        
        Raises:
            ValueError: If value is not numeric or is NaN
        """
        if pd.isna(value):
            raise ValueError("Cannot convert NaN to Decimal")
        
        # Reject non-numeric types (Timestamp, NaT, etc.)
        if isinstance(value, (pd.Timestamp, datetime)):
            raise ValueError(f"Cannot convert datetime/Timestamp to Decimal: {value}")
        
        # Convert to Decimal
        if isinstance(value, Decimal):
            decimal_value = value
        elif isinstance(value, (int, float)):
            # Convert to string first to avoid float precision issues
            decimal_value = Decimal(str(value))
        elif isinstance(value, str):
            # Handle Excel number formats
            try:
                cleaned = value.strip()
                
                # Handle parentheses for negatives: (100) → -100
                is_negative = False
                if cleaned.startswith('(') and cleaned.endswith(')'):
                    cleaned = cleaned[1:-1]
                    is_negative = True
                
                # Handle percentages: 50% → 0.50
                is_percentage = False
                if cleaned.endswith('%'):
                    cleaned = cleaned[:-1]
                    is_percentage = True
                
                # Remove commas: 1,000.50 → 1000.50
                cleaned = cleaned.replace(',', '')
                
                # Remove currency symbols
                for symbol in ['$', '€', '£', '¥', 'AED', 'SAR']:
                    cleaned = cleaned.replace(symbol, '')
                
                cleaned = cleaned.strip()
                
                # Convert to Decimal
                decimal_value = Decimal(cleaned)
                
                # Apply transformations
                if is_negative:
                    decimal_value = -decimal_value
                if is_percentage:
                    decimal_value = decimal_value / 100
                    
            except Exception as e:
                raise ValueError(f"Cannot convert string to Decimal: {value} ({str(e)})")
        else:
            raise ValueError(f"Cannot convert type {type(value)} to Decimal: {value}")
        
        # Quantize to 2 decimal places (matching Numeric(20,2) schema)
        return decimal_value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    def validate_data(
        self, 
        df: pd.DataFrame, 
        config
    ) -> List[str]:
        """
        Validate data against canonical schema
        
        Check:
        - Required fields are present
        - Data types match
        - Value ranges are valid
        
        Returns:
            List of validation errors (empty if all valid)
        """
        errors = []
        
        # Check required columns
        is_valid, missing = validate_columns(df.columns.tolist(), config)
        if not is_valid:
            errors.append(f"Missing required columns: {missing}")
        
        # TODO: Add more validation rules
        # - Check for negative revenues (potential data error)
        # - Check for duplicate records
        # - Check value ranges (e.g., percentages should be 0-100)
        
        return errors
