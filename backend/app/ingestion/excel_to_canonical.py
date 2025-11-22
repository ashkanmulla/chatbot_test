"""
Excel to Canonical Transformation
Transform Excel data into canonical tables in database
"""
from typing import Dict, Optional, List
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime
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
            
            # 7. Update sheet status
            sheet_record.profile_status = IngestionStatus.COMPLETED
            sheet_record.processed_at = datetime.now()
            
            self.db.commit()
            
            print(f"✅ Loaded: {sheet_record.sheet_name} → {rows_loaded} rows")
            return rows_loaded
            
        except Exception as e:
            self.db.rollback()
            sheet_record.profile_status = IngestionStatus.FAILED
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
                {kpi_name: "Revenue", entity: "Sales", month: 1, value: 100}
                {kpi_name: "Revenue", entity: "Sales", month: 2, value: 105}
                {kpi_name: "Revenue", entity: "Sales", month: 3, value: 110}
        """
        rows_loaded = 0
        year = year_hint or datetime.now().year
        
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
                    
                    try:
                        value_numeric = float(value)
                    except (ValueError, TypeError):
                        continue
                    
                    # Insert into fact table
                    fact = FactFinanceKPI(
                        entity=str(entity),
                        kpi_name=str(kpi_name),
                        scenario=str(scenario),
                        year=year,
                        month=month_num,
                        value=value_numeric,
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
            
            # Convert value to numeric
            try:
                value_numeric = float(value)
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
                    value=value_numeric,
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
                    value=value_numeric,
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
                    value=value_numeric,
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
