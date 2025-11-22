"""
Proactive Insight Generation Engine
SQL-based detectors for business insights
"""
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text, func
from datetime import datetime, timedelta
from decimal import Decimal

from app.db.models import ProactiveInsight
from app.config import settings


class InsightDetector:
    """
    Base class for insight detectors
    
    Each detector:
    - Runs SQL query against canonical fact tables
    - Identifies interesting patterns (variance, trends, anomalies)
    - Calculates severity score
    - Upserts ProactiveInsight records
    """
    
    name: str = "base_detector"
    threshold: float = 10.0  # Default threshold (%)
    
    def __init__(self, db: Session):
        self.db = db
    
    def run(self) -> List[ProactiveInsight]:
        """
        Run detector and return insights
        
        Override this method in subclasses
        """
        raise NotImplementedError
    
    def calculate_severity(
        self,
        percent_change: float,
        magnitude: float,
        is_negative: bool = True
    ) -> float:
        """
        Calculate severity score (0-100)
        
        Args:
            percent_change: Percentage change
            magnitude: Absolute value
            is_negative: True if negative change is bad
        
        Returns:
            Severity score (0-100)
        """
        # Base score from percent change
        score = min(abs(percent_change), 100)
        
        # Boost if very large magnitude
        if magnitude > 1_000_000:
            score = min(score * 1.5, 100)
        elif magnitude > 100_000:
            score = min(score * 1.2, 100)
        
        # Reduce if change is positive (for negative indicators)
        if not is_negative and percent_change > 0:
            score = score * 0.7
        
        return round(score, 2)
    
    def upsert_insight(
        self,
        metric_name: str,
        entity: Optional[str],
        period_type: str,
        period_start: datetime,
        period_end: datetime,
        current_value: Decimal,
        previous_value: Optional[Decimal],
        absolute_change: Optional[Decimal],
        percent_change: Optional[float],
        severity_score: float,
        raw_context: Optional[Dict] = None
    ) -> ProactiveInsight:
        """
        Create or update insight
        
        Upserts based on (metric_name, entity, period_start)
        """
        # Check if exists
        existing = self.db.query(ProactiveInsight).filter(
            ProactiveInsight.metric_name == metric_name,
            ProactiveInsight.entity == entity,
            ProactiveInsight.period_start == period_start,
            ProactiveInsight.detector_name == self.name
        ).first()
        
        if existing:
            # Update
            existing.current_value = current_value
            existing.previous_value = previous_value
            existing.absolute_change = absolute_change
            existing.percent_change = percent_change
            existing.severity_score = severity_score
            existing.raw_context_json = raw_context
            existing.is_active = True
            insight = existing
        else:
            # Create
            insight = ProactiveInsight(
                metric_name=metric_name,
                entity=entity,
                period_type=period_type,
                period_start=period_start,
                period_end=period_end,
                current_value=current_value,
                previous_value=previous_value,
                absolute_change=absolute_change,
                percent_change=percent_change,
                severity_score=severity_score,
                raw_context_json=raw_context,
                detector_name=self.name,
                is_active=True
            )
            self.db.add(insight)
        
        self.db.commit()
        self.db.refresh(insight)
        return insight


class BudgetVarianceDetector(InsightDetector):
    """
    Detect significant budget vs actual variances
    
    Finds: Revenue or Cost significantly above/below budget
    """
    
    name = "budget_variance"
    threshold = 10.0  # 10% variance threshold
    
    def run(self) -> List[ProactiveInsight]:
        """
        Find budget variances in last month for key metrics
        """
        insights = []
        
        try:
            # Get last complete month
            today = datetime.now()
            last_month_start = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
            last_month_end = today.replace(day=1) - timedelta(days=1)
            year = last_month_start.year
            month = last_month_start.month
            
            # Query budget vs actual for key metrics
            sql = text("""
                SELECT 
                    kpi_name,
                    entity,
                    SUM(CASE WHEN scenario = 'Actual' THEN value ELSE 0 END) as actual_value,
                    SUM(CASE WHEN scenario = 'Budget' THEN value ELSE 0 END) as budget_value
                FROM fact_finance_kpi
                WHERE year = :year 
                  AND month = :month
                  AND kpi_name IN ('Revenue', 'Cost', 'Profit')
                  AND scenario IN ('Actual', 'Budget')
                GROUP BY kpi_name, entity
                HAVING SUM(CASE WHEN scenario = 'Budget' THEN value ELSE 0 END) > 0
            """)
        
            results = self.db.execute(sql, {"year": year, "month": month})
            
            for row in results:
                actual = Decimal(str(row.actual_value or 0))
                budget = Decimal(str(row.budget_value or 0))
                
                if budget == 0:
                    continue
                
                variance = actual - budget
                variance_pct = float((variance / budget) * 100)
                
                # Only create insight if variance exceeds threshold
                if abs(variance_pct) >= self.threshold:
                    # Revenue below budget or Cost above budget = bad (higher severity)
                    is_negative = (row.kpi_name == 'Revenue' and variance_pct < 0) or \
                                 (row.kpi_name == 'Cost' and variance_pct > 0)
                    
                    severity = self.calculate_severity(
                        variance_pct,
                        float(abs(variance)),
                        is_negative
                    )
                    
                    insight = self.upsert_insight(
                        metric_name=f"{row.kpi_name}_Budget_Variance",
                        entity=row.entity,
                        period_type="monthly",
                        period_start=last_month_start,
                        period_end=last_month_end,
                        current_value=actual,
                        previous_value=budget,
                        absolute_change=variance,
                        percent_change=variance_pct,
                        severity_score=severity,
                        raw_context={
                            "kpi_name": row.kpi_name,
                            "actual": float(actual),
                            "budget": float(budget),
                            "variance": float(variance),
                            "variance_pct": variance_pct
                        }
                    )
                    insights.append(insight)
            
        except Exception as e:
            print(f"❌ BudgetVarianceDetector error: {str(e)}")
        
        return insights


class MonthOverMonthTrendDetector(InsightDetector):
    """
    Detect significant month-over-month changes
    
    Finds: Sudden spikes or drops in key metrics
    """
    
    name = "mom_trend"
    threshold = 15.0  # 15% change threshold
    
    def run(self) -> List[ProactiveInsight]:
        """
        Find month-over-month changes for key metrics
        """
        insights = []
        
        # Get last two months
        today = datetime.now()
        current_month_start = today.replace(day=1)
        last_month_start = (current_month_start - timedelta(days=1)).replace(day=1)
        last_month_end = current_month_start - timedelta(days=1)
        
        current_year = current_month_start.year
        current_month = current_month_start.month
        last_year = last_month_start.year
        last_month = last_month_start.month
        
        # Query current vs previous month
        sql = text("""
            SELECT 
                kpi_name,
                entity,
                SUM(CASE WHEN year = :current_year AND month = :current_month THEN value ELSE 0 END) as current_value,
                SUM(CASE WHEN year = :last_year AND month = :last_month THEN value ELSE 0 END) as previous_value
            FROM fact_finance_kpi
            WHERE (year = :current_year AND month = :current_month)
               OR (year = :last_year AND month = :last_month)
              AND scenario = 'Actual'
              AND kpi_name IN ('Revenue', 'Cost', 'Profit')
            GROUP BY kpi_name, entity
            HAVING SUM(CASE WHEN year = :last_year AND month = :last_month THEN value ELSE 0 END) > 0
        """)
        
        results = self.db.execute(sql, {
            "current_year": current_year,
            "current_month": current_month,
            "last_year": last_year,
            "last_month": last_month
        })
        
        for row in results:
            current = Decimal(str(row.current_value or 0))
            previous = Decimal(str(row.previous_value or 0))
            
            if previous == 0:
                continue
            
            change = current - previous
            change_pct = float((change / previous) * 100)
            
            if abs(change_pct) >= self.threshold:
                is_negative = (row.kpi_name in ['Revenue', 'Profit'] and change_pct < 0) or \
                             (row.kpi_name == 'Cost' and change_pct > 0)
                
                severity = self.calculate_severity(
                    change_pct,
                    float(abs(change)),
                    is_negative
                )
                
                insight = self.upsert_insight(
                    metric_name=f"{row.kpi_name}_MoM",
                    entity=row.entity,
                    period_type="monthly",
                    period_start=current_month_start,
                    period_end=datetime.now(),
                    current_value=current,
                    previous_value=previous,
                    absolute_change=change,
                    percent_change=change_pct,
                    severity_score=severity,
                    raw_context={
                        "kpi_name": row.kpi_name,
                        "current_month": f"{current_year}-{current_month:02d}",
                        "previous_month": f"{last_year}-{last_month:02d}"
                    }
                )
                insights.append(insight)
        
        return insights


class ConsecutiveDeclineDetector(InsightDetector):
    """
    Detect 3 consecutive months of decline
    
    Finds: Sustained negative trends
    """
    
    name = "consecutive_decline"
    threshold = 0.0  # Any decline for 3 months
    
    def run(self) -> List[ProactiveInsight]:
        """
        Find metrics declining for 3+ consecutive months
        """
        insights = []
        
        # Get last 4 months to detect 3 consecutive declines
        today = datetime.now()
        months = []
        for i in range(4):
            month_start = (today.replace(day=1) - timedelta(days=i*30)).replace(day=1)
            months.append((month_start.year, month_start.month))
        
        # Query last 4 months
        sql = text("""
            SELECT 
                kpi_name,
                entity,
                year,
                month,
                SUM(value) as value
            FROM fact_finance_kpi
            WHERE (year, month) IN (
                (:y1, :m1), (:y2, :m2), (:y3, :m3), (:y4, :m4)
            )
            AND scenario = 'Actual'
            AND kpi_name IN ('Revenue', 'Profit')
            GROUP BY kpi_name, entity, year, month
            ORDER BY kpi_name, entity, year DESC, month DESC
        """)
        
        results = self.db.execute(sql, {
            "y1": months[0][0], "m1": months[0][1],
            "y2": months[1][0], "m2": months[1][1],
            "y3": months[2][0], "m3": months[2][1],
            "y4": months[3][0], "m4": months[3][1]
        })
        
        # Group by kpi_name and entity
        data_by_key = {}
        for row in results:
            key = (row.kpi_name, row.entity)
            if key not in data_by_key:
                data_by_key[key] = []
            data_by_key[key].append({
                "year": row.year,
                "month": row.month,
                "value": Decimal(str(row.value))
            })
        
        # Check for consecutive declines
        for (kpi_name, entity), values in data_by_key.items():
            if len(values) < 4:
                continue
            
            # Sort by year, month descending (most recent first)
            values = sorted(values, key=lambda x: (x['year'], x['month']), reverse=True)
            
            # Check if last 3 months are all declining
            is_declining = True
            for i in range(3):
                if values[i]['value'] >= values[i+1]['value']:
                    is_declining = False
                    break
            
            if is_declining:
                current = values[0]['value']
                three_months_ago = values[3]['value']
                change = current - three_months_ago
                change_pct = float((change / three_months_ago) * 100) if three_months_ago > 0 else 0
                
                severity = min(abs(change_pct) * 1.5, 100)  # Boost severity for trends
                
                period_start = datetime(values[2]['year'], values[2]['month'], 1)
                period_end = datetime.now()
                
                insight = self.upsert_insight(
                    metric_name=f"{kpi_name}_Decline_Trend",
                    entity=entity,
                    period_type="quarterly",
                    period_start=period_start,
                    period_end=period_end,
                    current_value=current,
                    previous_value=three_months_ago,
                    absolute_change=change,
                    percent_change=change_pct,
                    severity_score=severity,
                    raw_context={
                        "kpi_name": kpi_name,
                        "months_declining": 3,
                        "trend": [float(v['value']) for v in values[:4]]
                    }
                )
                insights.append(insight)
        
        return insights


class InsightEngine:
    """
    Orchestrate all insight detectors
    
    Usage:
        engine = InsightEngine(db)
        insights = engine.run_all_detectors()
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.detectors = [
            BudgetVarianceDetector(db),
            MonthOverMonthTrendDetector(db),
            ConsecutiveDeclineDetector(db)
        ]
    
    def run_all_detectors(self) -> List[ProactiveInsight]:
        """
        Run all detectors and return combined insights
        
        Returns:
            List of ProactiveInsight records
        """
        all_insights = []
        
        for detector in self.detectors:
            print(f"🔍 Running detector: {detector.name}")
            try:
                insights = detector.run()
                all_insights.extend(insights)
                print(f"  ✅ Found {len(insights)} insights")
            except Exception as e:
                print(f"  ❌ Error: {str(e)}")
        
        return all_insights
    
    def deactivate_stale_insights(self, days: int = 7):
        """
        Mark insights older than N days as inactive
        
        Args:
            days: Number of days before marking stale
        """
        cutoff = datetime.now() - timedelta(days=days)
        
        stale_count = self.db.query(ProactiveInsight).filter(
            ProactiveInsight.created_at < cutoff,
            ProactiveInsight.is_active == True
        ).update({"is_active": False})
        
        self.db.commit()
        print(f"🧹 Deactivated {stale_count} stale insights")
