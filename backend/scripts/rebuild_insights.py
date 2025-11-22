#!/usr/bin/env python3
"""
Rebuild Insights CLI
Run all insight detectors and regenerate insights
"""
import sys
import os

# Add parent directory to path so we can import app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.db.connection import SessionLocal
from app.proactive.insight_engine import InsightEngine


def main():
    """
    Main entry point for rebuilding insights
    
    Usage:
        python backend/scripts/rebuild_insights.py
    """
    print("=" * 60)
    print("CEO Analytics Chatbot - Insight Rebuild")
    print("=" * 60)
    print()
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Initialize insight engine
        print("📊 Initializing Insight Engine...")
        engine = InsightEngine(db)
        print(f"   Loaded {len(engine.detectors)} detectors")
        print()
        
        # Run all detectors
        print("🔍 Running all detectors...")
        print()
        insights = engine.run_all_detectors()
        print()
        
        # Deactivate stale insights
        print("🧹 Cleaning up stale insights...")
        engine.deactivate_stale_insights(days=7)
        print()
        
        # Summary
        print("=" * 60)
        print(f"✅ Successfully generated {len(insights)} insights")
        print("=" * 60)
        print()
        
        # Show top 5 insights
        if insights:
            print("Top 5 Insights (by severity):")
            print()
            sorted_insights = sorted(insights, key=lambda x: x.severity_score, reverse=True)[:5]
            for i, insight in enumerate(sorted_insights, 1):
                print(f"{i}. {insight.metric_name} ({insight.entity or 'All'})")
                print(f"   Period: {insight.period_start.date()} to {insight.period_end.date()}")
                print(f"   Change: {insight.percent_change:+.1f}%" if insight.percent_change else "   Change: N/A")
                print(f"   Severity: {insight.severity_score:.0f}/100")
                print()
        
        print("💡 Tip: View insights in the frontend 'Good morning' section")
        print("   or call GET /api/home/insights endpoint")
        print()
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        db.close()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
