"""
Excel Ingestion Script
Batch process Excel files into canonical tables
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.config import settings
from app.db.connection import SessionLocal, init_db
from app.ingestion.excel_catalog import ExcelCatalog
from app.ingestion.excel_profile import ExcelProfiler
from app.ingestion.excel_to_canonical import CanonicalTransformer
from app.qa.validators import DataQualityValidator
import argparse
from datetime import datetime


def scan_files(db):
    """
    Scan base_data/ directory for Excel files
    """
    print("\n" + "="*60)
    print("📂 SCANNING FILES")
    print("="*60)
    print(f"Base path: {settings.BASE_DATA_PATH}")
    
    catalog = ExcelCatalog()
    stats = catalog.scan_directory(db)
    
    print(f"\n📊 Scan Results:")
    print(f"  Files found: {stats['files_found']}")
    print(f"  New files:   {stats['new_files']}")
    print(f"  Sheets:      {stats['sheets_found']}")
    
    return stats


def profile_sheets(db):
    """
    Profile all sheets with PENDING status
    """
    print("\n" + "="*60)
    print("🔍 PROFILING SHEETS")
    print("="*60)
    
    profiler = ExcelProfiler()
    stats = profiler.profile_all_pending(db)
    
    print(f"\n📊 Profile Results:")
    print(f"  Total sheets:  {stats['total']}")
    print(f"  Completed:     {stats['completed']}")
    print(f"  Failed:        {stats['failed']}")
    
    if stats['by_type']:
        print(f"\n  By type:")
        for sheet_type, count in stats['by_type'].items():
            print(f"    {sheet_type}: {count}")
    
    return stats


def load_data(db, year_hint=None):
    """
    Load profiled sheets into canonical tables
    """
    print("\n" + "="*60)
    print("📥 LOADING DATA")
    print("="*60)
    
    from app.ingestion.excel_catalog import ExcelCatalog
    catalog = ExcelCatalog()
    
    # Get all profiled sheets (status = COMPLETED, ready for ETL)
    sheets = catalog.get_profiled_sheets(db)
    transformer = CanonicalTransformer(db)
    
    total_rows = 0
    successful = 0
    failed = 0
    
    for sheet in sheets:
        rows = transformer.load_sheet_to_canonical(sheet.id, year_hint)
        if rows is not None:
            total_rows += rows
            successful += 1
        else:
            failed += 1
    
    print(f"\n📊 Load Results:")
    print(f"  Sheets processed: {successful + failed}")
    print(f"  Successful:       {successful}")
    print(f"  Failed:           {failed}")
    print(f"  Total rows:       {total_rows}")
    
    return {
        'sheets_processed': successful + failed,
        'successful': successful,
        'failed': failed,
        'total_rows': total_rows
    }


def run_qa_checks(db):
    """
    Run quality assurance checks
    """
    print("\n" + "="*60)
    print("✔️  QUALITY ASSURANCE")
    print("="*60)
    
    validator = DataQualityValidator(db)
    summary = validator.run_all_checks()
    
    print(f"\n📊 QA Results:")
    print(f"  Missing months: {summary['missing_months_warnings']} warnings")
    print(f"  Duplicates:     {summary['duplicate_warnings']} warnings")
    print(f"  Negative values: {summary['negative_value_warnings']} warnings")
    
    return summary


def main():
    """
    Main CLI entry point
    """
    parser = argparse.ArgumentParser(description='CEO Analytics - Excel Ingestion Pipeline')
    parser.add_argument(
        '--step',
        choices=['scan', 'profile', 'load', 'qa', 'all'],
        default='all',
        help='Which step to run (default: all)'
    )
    parser.add_argument(
        '--year',
        type=int,
        help='Year hint for sheets without explicit dates (default: current year)'
    )
    parser.add_argument(
        '--init-db',
        action='store_true',
        help='Initialize database schema before running'
    )
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("🚀 CEO ANALYTICS - EXCEL INGESTION PIPELINE")
    print("="*60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Initialize database if requested
    if args.init_db:
        print("\n📦 Initializing database schema...")
        init_db()
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Run requested steps
        if args.step in ['scan', 'all']:
            scan_files(db)
        
        if args.step in ['profile', 'all']:
            profile_sheets(db)
        
        if args.step in ['load', 'all']:
            load_data(db, args.year)
        
        if args.step in ['qa', 'all']:
            run_qa_checks(db)
        
        print("\n" + "="*60)
        print("✅ INGESTION COMPLETE")
        print("="*60)
        print(f"Finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    finally:
        db.close()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
