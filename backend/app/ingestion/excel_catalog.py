"""
Excel File Cataloging
Scan and catalog uploaded Excel files, extract metadata
"""
from pathlib import Path
from typing import Dict, List
import openpyxl
import os
from datetime import datetime
from sqlalchemy.orm import Session

from app.config import settings
from app.db.models import FileCatalog, SheetCatalog, IngestionStatus


class ExcelCatalog:
    """
    Catalog Excel files and extract high-level metadata
    """
    
    def __init__(self, base_path: str = None):
        self.base_path = Path(base_path or settings.BASE_DATA_PATH)
    
    def scan_directory(self, db: Session) -> Dict[str, int]:
        """
        Scan base_data/ directory for all Excel files
        
        Returns:
            Stats dict: {
                'files_found': int,
                'new_files': int,
                'sheets_found': int
            }
        """
        stats = {'files_found': 0, 'new_files': 0, 'sheets_found': 0}
        
        if not self.base_path.exists():
            print(f"⚠️  Base path does not exist: {self.base_path}")
            print(f"Creating directory: {self.base_path}")
            self.base_path.mkdir(parents=True, exist_ok=True)
            return stats
        
        # Find all Excel files recursively
        excel_files = list(self.base_path.rglob('*.xlsx')) + list(self.base_path.rglob('*.xls'))
        stats['files_found'] = len(excel_files)
        
        for file_path in excel_files:
            # Skip temporary files
            if file_path.name.startswith('~$'):
                continue
            
            # Check if already cataloged
            file_path_str = str(file_path.resolve())
            existing = db.query(FileCatalog).filter(
                FileCatalog.file_path == file_path_str
            ).first()
            
            file_stats = os.stat(file_path)
            last_modified = datetime.fromtimestamp(file_stats.st_mtime)
            
            if existing:
                # Update if modified
                if existing.last_modified_at != last_modified:
                    existing.last_modified_at = last_modified
                    existing.ingestion_status = IngestionStatus.PENDING
                    print(f"📝 Updated: {file_path.name}")
            else:
                # Catalog new file
                file_record = self._catalog_file(file_path, db)
                if file_record:
                    stats['new_files'] += 1
                    stats['sheets_found'] += len(file_record.sheets)
        
        db.commit()
        return stats
    
    def _catalog_file(self, file_path: Path, db: Session) -> FileCatalog:
        """
        Extract metadata from a single Excel file and create catalog entry
        
        Args:
            file_path: Path to Excel file
            db: Database session
        
        Returns:
            FileCatalog record (or None if failed)
        """
        try:
            file_stats = os.stat(file_path)
            file_size_mb = file_stats.st_size / (1024 * 1024)
            last_modified = datetime.fromtimestamp(file_stats.st_mtime)
            
            # Create file record
            file_record = FileCatalog(
                file_path=str(file_path.resolve()),
                file_name=file_path.name,
                file_size_mb=round(file_size_mb, 2),
                last_modified_at=last_modified,
                ingestion_status=IngestionStatus.PENDING
            )
            db.add(file_record)
            db.flush()  # Get ID
            
            # Scan sheets
            workbook = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
            
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                
                # Get dimensions
                max_row = sheet.max_row
                max_col = sheet.max_column
                
                # Create sheet record
                sheet_record = SheetCatalog(
                    file_id=file_record.id,
                    sheet_name=sheet_name,
                    rows=max_row,
                    columns=max_col,
                    profile_status=IngestionStatus.PENDING
                )
                db.add(sheet_record)
            
            workbook.close()
            
            print(f"✅ Cataloged: {file_path.name} ({len(workbook.sheetnames)} sheets)")
            return file_record
            
        except Exception as e:
            print(f"❌ Error cataloging {file_path.name}: {str(e)}")
            return None
    
    def get_pending_files(self, db: Session) -> List[FileCatalog]:
        """
        Get all files that need processing
        """
        return db.query(FileCatalog).filter(
            FileCatalog.ingestion_status == IngestionStatus.PENDING
        ).all()
    
    def get_pending_sheets(self, db: Session) -> List[SheetCatalog]:
        """
        Get all sheets that need profiling (status = PENDING)
        """
        return db.query(SheetCatalog).filter(
            SheetCatalog.profile_status == IngestionStatus.PENDING
        ).all()
    
    def get_profiled_sheets(self, db: Session) -> List[SheetCatalog]:
        """
        Get all sheets that have been profiled and are ready for ETL
        
        Criteria:
        - profile_status = COMPLETED (profiling done)
        - processed_at IS NULL (not yet loaded into canonical tables)
        """
        return db.query(SheetCatalog).filter(
            SheetCatalog.profile_status == IngestionStatus.COMPLETED,
            SheetCatalog.processed_at == None
        ).all()
