"""
ZIP Processor
Handles expansion of ZIP archives and batch processing of contained documents
"""

import zipfile
import io
import os
from typing import List, Dict, Tuple, Optional
from .document_processor import DocumentProcessor, DocumentChunk


class ZipProcessor:
    """Process ZIP archives containing multiple documents"""
    
    def __init__(self, document_processor: Optional[DocumentProcessor] = None):
        """
        Initialize ZIP processor
        
        Args:
            document_processor: DocumentProcessor instance (creates one if not provided)
        """
        self.doc_processor = document_processor or DocumentProcessor()
    
    def process_zip(self, zip_path: str) -> Dict[str, List[DocumentChunk]]:
        """
        Process all supported files in a ZIP archive
        
        Args:
            zip_path: Path to ZIP file
            
        Returns:
            Dictionary mapping filenames to their chunks
        """
        results = {}
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_file:
                for file_info in zip_file.filelist:
                    # Skip directories
                    if file_info.is_dir():
                        continue
                    
                    filename = os.path.basename(file_info.filename)
                    
                    # Skip hidden files and system files
                    if filename.startswith('.') or filename.startswith('_'):
                        continue
                    
                    # Check if supported format
                    if not self.doc_processor.is_supported(filename):
                        print(f"Skipping unsupported file: {filename}")
                        continue
                    
                    try:
                        # Extract file bytes
                        file_bytes = zip_file.read(file_info.filename)
                        
                        # Process the file
                        chunks = self.doc_processor.process_bytes(file_bytes, filename)
                        results[filename] = chunks
                        
                        print(f"Processed {filename}: {len(chunks)} chunks")
                    except Exception as e:
                        print(f"Error processing {filename} from ZIP: {e}")
                        continue
        
        except Exception as e:
            print(f"Error opening ZIP file: {e}")
            raise
        
        return results
    
    def process_zip_bytes(self, zip_bytes: bytes) -> Dict[str, List[DocumentChunk]]:
        """
        Process all supported files in a ZIP archive from bytes
        
        Args:
            zip_bytes: ZIP file content as bytes
            
        Returns:
            Dictionary mapping filenames to their chunks
        """
        results = {}
        
        try:
            with zipfile.ZipFile(io.BytesIO(zip_bytes), 'r') as zip_file:
                for file_info in zip_file.filelist:
                    # Skip directories
                    if file_info.is_dir():
                        continue
                    
                    filename = os.path.basename(file_info.filename)
                    
                    # Skip hidden files and system files
                    if filename.startswith('.') or filename.startswith('_'):
                        continue
                    
                    # Check if supported format
                    if not self.doc_processor.is_supported(filename):
                        print(f"Skipping unsupported file: {filename}")
                        continue
                    
                    try:
                        # Extract file bytes
                        file_bytes = zip_file.read(file_info.filename)
                        
                        # Process the file
                        chunks = self.doc_processor.process_bytes(file_bytes, filename)
                        results[filename] = chunks
                        
                        print(f"Processed {filename}: {len(chunks)} chunks")
                    except Exception as e:
                        print(f"Error processing {filename} from ZIP: {e}")
                        continue
        
        except Exception as e:
            print(f"Error opening ZIP bytes: {e}")
            raise
        
        return results
    
    def get_file_list(self, zip_path: str) -> List[Tuple[str, str, int]]:
        """
        Get list of files in ZIP archive
        
        Args:
            zip_path: Path to ZIP file
            
        Returns:
            List of tuples (filename, format, size_bytes)
        """
        files = []
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_file:
                for file_info in zip_file.filelist:
                    if file_info.is_dir():
                        continue
                    
                    filename = os.path.basename(file_info.filename)
                    if filename.startswith('.') or filename.startswith('_'):
                        continue
                    
                    ext = os.path.splitext(filename.lower())[1]
                    file_format = self.doc_processor.SUPPORTED_FORMATS.get(ext, 'Unknown')
                    
                    files.append((filename, file_format, file_info.file_size))
        
        except Exception as e:
            print(f"Error reading ZIP file list: {e}")
            raise
        
        return files


def process_zip_archive(zip_path: str) -> Dict[str, List[DocumentChunk]]:
    """
    Convenience function to process a ZIP archive
    
    Args:
        zip_path: Path to ZIP file
        
    Returns:
        Dictionary mapping filenames to their chunks
    """
    processor = ZipProcessor()
    return processor.process_zip(zip_path)


def process_zip_bytes(zip_bytes: bytes) -> Dict[str, List[DocumentChunk]]:
    """
    Convenience function to process ZIP archive from bytes
    
    Args:
        zip_bytes: ZIP file content as bytes
        
    Returns:
        Dictionary mapping filenames to their chunks
    """
    processor = ZipProcessor()
    return processor.process_zip_bytes(zip_bytes)
