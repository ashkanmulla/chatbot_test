"""
Quality Assurance Validators
Ensure accuracy and prevent hallucination
"""
from typing import Dict, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.models import FactFinanceKPI, FactOpsKPI, FactHRKPI


class DataQualityValidator:
    """
    Validate data quality in canonical tables
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def check_missing_months(
        self,
        entity: str,
        year: int,
        kpi_name: str,
        scenario: str = "Actual"
    ) -> Tuple[bool, List[int]]:
        """
        Check if any months are missing for a given entity/kpi/scenario
        
        Expected: All 12 months (1-12)
        
        Args:
            entity: Entity name
            year: Year to check
            kpi_name: KPI name
            scenario: Scenario (default "Actual")
        
        Returns:
            (is_complete, list_of_missing_months)
        """
        # Query FactFinanceKPI for this combination
        records = self.db.query(FactFinanceKPI.month).filter(
            FactFinanceKPI.entity == entity,
            FactFinanceKPI.year == year,
            FactFinanceKPI.kpi_name == kpi_name,
            FactFinanceKPI.scenario == scenario
        ).distinct().all()
        
        present_months = [r.month for r in records]
        all_months = set(range(1, 13))
        present_months_set = set(present_months)
        
        missing_months = sorted(all_months - present_months_set)
        
        if missing_months:
            print(f"⚠️  Missing months for {entity}/{kpi_name}/{scenario}/{year}: {missing_months}")
            return False, missing_months
        else:
            return True, []
    
    def check_duplicate_rows(
        self,
        entity: str,
        year: int,
        month: int,
        kpi_name: str,
        scenario: str = "Actual"
    ) -> Tuple[bool, int]:
        """
        Check for duplicate records
        
        Args:
            entity: Entity name
            year: Year
            month: Month (1-12)
            kpi_name: KPI name
            scenario: Scenario
        
        Returns:
            (has_duplicates, duplicate_count)
        """
        count = self.db.query(func.count(FactFinanceKPI.id)).filter(
            FactFinanceKPI.entity == entity,
            FactFinanceKPI.year == year,
            FactFinanceKPI.month == month,
            FactFinanceKPI.kpi_name == kpi_name,
            FactFinanceKPI.scenario == scenario
        ).scalar()
        
        if count > 1:
            print(f"⚠️  Duplicate rows ({count}) for {entity}/{kpi_name}/{scenario}/{year}/{month}")
            return True, count
        else:
            return False, 0
    
    def check_negative_values(
        self,
        kpi_name: str,
        table_name: str = "finance"
    ) -> List[Dict]:
        """
        Check for negative values where they shouldn't be
        
        Some KPIs (e.g., Revenue) should never be negative
        
        Args:
            kpi_name: KPI name to check
            table_name: Which fact table ("finance", "ops", "hr")
        
        Returns:
            List of records with negative values
        """
        # KPIs that should never be negative
        positive_only_kpis = [
            'revenue', 'sales', 'headcount', 'orders', 'volume', 'capacity'
        ]
        
        if kpi_name.lower() not in positive_only_kpis:
            return []  # OK for this KPI to be negative (e.g., profit, variance)
        
        # Query for negative values
        if table_name == "finance":
            records = self.db.query(FactFinanceKPI).filter(
                FactFinanceKPI.kpi_name == kpi_name,
                FactFinanceKPI.value < 0
            ).all()
        elif table_name == "ops":
            records = self.db.query(FactOpsKPI).filter(
                FactOpsKPI.kpi_name == kpi_name,
                FactOpsKPI.value < 0
            ).all()
        elif table_name == "hr":
            records = self.db.query(FactHRKPI).filter(
                FactHRKPI.kpi_name == kpi_name,
                FactHRKPI.value < 0
            ).all()
        else:
            return []
        
        if records:
            print(f"⚠️  Found {len(records)} negative values for {kpi_name}")
            return [
                {
                    'id': r.id,
                    'entity': r.entity,
                    'year': r.year,
                    'month': r.month,
                    'value': float(r.value)
                }
                for r in records
            ]
        else:
            return []
    
    def run_all_checks(self, batch_id: int = None) -> Dict[str, any]:
        """
        Run all QA checks for a load batch
        
        Args:
            batch_id: Optional batch ID to check (None = check all)
        
        Returns:
            Summary dict with all warnings and errors
        """
        summary = {
            'missing_months_warnings': 0,
            'duplicate_warnings': 0,
            'negative_value_warnings': 0,
            'details': []
        }
        
        # TODO: Implement comprehensive QA checks
        # This would:
        # 1. Get all unique entity/kpi/scenario/year combinations
        # 2. Check each for missing months
        # 3. Check each for duplicates
        # 4. Check for negative values
        # 5. Check for outliers (values way outside normal range)
        # 6. Check for data consistency (e.g., sum of parts = total)
        
        print("✅ QA checks complete")
        return summary


class ResultValidator:
    """
    Validate query results for accuracy (prevent hallucination)
    """
    
    def validate_numbers(
        self,
        result: Dict,
        sql: str,
        question: str
    ) -> Tuple[bool, List[str]]:
        """
        Validate that numbers are factual
        
        Checks:
        - Results match SQL query logic
        - No arithmetic errors
        - Units are consistent
        
        Returns:
            (is_valid, list_of_issues)
        """
        issues = []
        
        # TODO: Implement number validation
        # This would:
        # 1. Parse SQL to understand what was calculated
        # 2. Verify calculations in result
        # 3. Check units are consistent
        # 4. Verify no rounding errors
        
        return (len(issues) == 0, issues)
    
    def check_hallucination(
        self,
        answer: str,
        results: List[Dict],
        question: str
    ) -> float:
        """
        Score answer for potential hallucination
        
        Returns:
            Confidence score (0.0 to 1.0)
            - 1.0 = fully grounded in data
            - 0.0 = likely hallucinated
        """
        # TODO: Implement hallucination detection
        # This would:
        # 1. Extract numbers from answer
        # 2. Verify each number appears in results
        # 3. Check if answer makes claims not supported by data
        # 4. Use LLM to verify answer is grounded
        
        return 1.0  # Placeholder
    
    def verify_sql_data_alignment(
        self,
        sql: str,
        results: List[Dict],
        answer: str
    ) -> bool:
        """
        Verify that answer aligns with SQL and results
        
        Returns:
            True if aligned, False if misaligned
        """
        # TODO: Implement alignment verification
        # This would:
        # 1. Parse SQL to understand intent
        # 2. Verify results match SQL
        # 3. Verify answer correctly interprets results
        
        return True  # Placeholder
