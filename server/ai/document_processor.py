"""
Document Processor
Handles extraction of text from multiple file formats:
- PDF (using pdfplumber for better layout preservation)
- DOCX (Microsoft Word documents)
- XLSX (Excel spreadsheets)
- HTML (web pages with cleaning)
- TXT (plain text)
"""

import os
import io
import re
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass

import pdfplumber
from docx import Document as DocxDocument
from openpyxl import load_workbook
from bs4 import BeautifulSoup


@dataclass
class DocumentChunk:
    """Represents a chunk of text from a document"""
    content: str
    metadata: Dict[str, Any]
    page_number: Optional[int] = None
    section: Optional[str] = None
    

class DocumentProcessor:
    """Unified document processor for multiple file formats"""
    
    SUPPORTED_FORMATS = {
        '.pdf': 'PDF',
        '.docx': 'Microsoft Word',
        '.xlsx': 'Microsoft Excel',
        '.html': 'HTML',
        '.htm': 'HTML',
        '.txt': 'Plain Text',
    }
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize document processor
        
        Args:
            chunk_size: Target size for text chunks (characters)
            chunk_overlap: Overlap between chunks for context continuity
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def is_supported(self, filename: str) -> bool:
        """Check if file format is supported"""
        ext = os.path.splitext(filename.lower())[1]
        return ext in self.SUPPORTED_FORMATS
    
    def process_file(self, file_path: str, filename: str) -> List[DocumentChunk]:
        """
        Process a file and extract text chunks
        
        Args:
            file_path: Path to the file
            filename: Original filename (for extension detection)
            
        Returns:
            List of DocumentChunk objects
        """
        ext = os.path.splitext(filename.lower())[1]
        
        if ext == '.pdf':
            return self._process_pdf(file_path, filename)
        elif ext == '.docx':
            return self._process_docx(file_path, filename)
        elif ext == '.xlsx':
            return self._process_xlsx(file_path, filename)
        elif ext in ['.html', '.htm']:
            return self._process_html(file_path, filename)
        elif ext == '.txt':
            return self._process_txt(file_path, filename)
        else:
            raise ValueError(f"Unsupported file format: {ext}")
    
    def process_bytes(self, file_bytes: bytes, filename: str) -> List[DocumentChunk]:
        """
        Process file from bytes
        
        Args:
            file_bytes: File content as bytes
            filename: Original filename
            
        Returns:
            List of DocumentChunk objects
        """
        ext = os.path.splitext(filename.lower())[1]
        
        if ext == '.pdf':
            return self._process_pdf_bytes(file_bytes, filename)
        elif ext == '.docx':
            return self._process_docx_bytes(file_bytes, filename)
        elif ext == '.xlsx':
            return self._process_xlsx_bytes(file_bytes, filename)
        elif ext in ['.html', '.htm']:
            return self._process_html_bytes(file_bytes, filename)
        elif ext == '.txt':
            return self._process_txt_bytes(file_bytes, filename)
        else:
            raise ValueError(f"Unsupported file format: {ext}")
    
    def _process_pdf(self, file_path: str, filename: str) -> List[DocumentChunk]:
        """Extract text from PDF file"""
        chunks = []
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, start=1):
                    text = page.extract_text()
                    if text and text.strip():
                        # Split page text into chunks
                        page_chunks = self._chunk_text(
                            text,
                            metadata={
                                'filename': filename,
                                'format': 'PDF',
                                'page': page_num,
                                'total_pages': len(pdf.pages)
                            },
                            page_number=page_num
                        )
                        chunks.extend(page_chunks)
        except Exception as e:
            print(f"Error processing PDF {filename}: {e}")
            raise
        
        return chunks
    
    def _process_pdf_bytes(self, file_bytes: bytes, filename: str) -> List[DocumentChunk]:
        """Extract text from PDF bytes"""
        chunks = []
        
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page_num, page in enumerate(pdf.pages, start=1):
                    text = page.extract_text()
                    if text and text.strip():
                        page_chunks = self._chunk_text(
                            text,
                            metadata={
                                'filename': filename,
                                'format': 'PDF',
                                'page': page_num,
                                'total_pages': len(pdf.pages)
                            },
                            page_number=page_num
                        )
                        chunks.extend(page_chunks)
        except Exception as e:
            print(f"Error processing PDF bytes for {filename}: {e}")
            raise
        
        return chunks
    
    def _process_docx(self, file_path: str, filename: str) -> List[DocumentChunk]:
        """Extract text from DOCX file"""
        try:
            doc = DocxDocument(file_path)
            return self._extract_docx_content(doc, filename)
        except Exception as e:
            print(f"Error processing DOCX {filename}: {e}")
            raise
    
    def _process_docx_bytes(self, file_bytes: bytes, filename: str) -> List[DocumentChunk]:
        """Extract text from DOCX bytes"""
        try:
            doc = DocxDocument(io.BytesIO(file_bytes))
            return self._extract_docx_content(doc, filename)
        except Exception as e:
            print(f"Error processing DOCX bytes for {filename}: {e}")
            raise
    
    def _extract_docx_content(self, doc: DocxDocument, filename: str) -> List[DocumentChunk]:
        """Extract content from DOCX document object"""
        chunks = []
        current_section = None
        section_text = []
        
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            
            # Detect headings (usually bold or specific styles)
            is_heading = para.style.name.startswith('Heading')
            
            if is_heading:
                # Save previous section
                if section_text:
                    full_text = '\n'.join(section_text)
                    chunks.extend(self._chunk_text(
                        full_text,
                        metadata={
                            'filename': filename,
                            'format': 'DOCX',
                            'section': current_section
                        },
                        section=current_section
                    ))
                
                # Start new section
                current_section = text
                section_text = []
            else:
                section_text.append(text)
        
        # Save last section
        if section_text:
            full_text = '\n'.join(section_text)
            chunks.extend(self._chunk_text(
                full_text,
                metadata={
                    'filename': filename,
                    'format': 'DOCX',
                    'section': current_section
                },
                section=current_section
            ))
        
        return chunks
    
    def _process_xlsx(self, file_path: str, filename: str) -> List[DocumentChunk]:
        """Extract text from XLSX file"""
        try:
            wb = load_workbook(file_path, read_only=True, data_only=True)
            return self._extract_xlsx_content(wb, filename)
        except Exception as e:
            print(f"Error processing XLSX {filename}: {e}")
            raise
    
    def _process_xlsx_bytes(self, file_bytes: bytes, filename: str) -> List[DocumentChunk]:
        """Extract text from XLSX bytes"""
        try:
            wb = load_workbook(io.BytesIO(file_bytes), read_only=True, data_only=True)
            return self._extract_xlsx_content(wb, filename)
        except Exception as e:
            print(f"Error processing XLSX bytes for {filename}: {e}")
            raise
    
    def _extract_xlsx_content(self, wb, filename: str) -> List[DocumentChunk]:
        """Extract content from XLSX workbook object"""
        chunks = []
        
        for sheet_name in wb.sheetnames:
            sheet = wb[sheet_name]
            rows_text = []
            
            # Get headers (first row)
            headers = []
            for cell in sheet[1]:
                if cell.value:
                    headers.append(str(cell.value))
            
            # Process data rows
            for row in sheet.iter_rows(min_row=2, values_only=True):
                # Skip empty rows
                if not any(row):
                    continue
                
                # Create row text
                row_parts = []
                for i, value in enumerate(row):
                    if value is not None:
                        header = headers[i] if i < len(headers) else f"Column{i+1}"
                        row_parts.append(f"{header}: {value}")
                
                if row_parts:
                    rows_text.append(" | ".join(row_parts))
            
            if rows_text:
                # Chunk the sheet content
                sheet_text = '\n'.join(rows_text)
                chunks.extend(self._chunk_text(
                    sheet_text,
                    metadata={
                        'filename': filename,
                        'format': 'XLSX',
                        'sheet': sheet_name
                    },
                    section=sheet_name
                ))
        
        return chunks
    
    def _process_html(self, file_path: str, filename: str) -> List[DocumentChunk]:
        """Extract text from HTML file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            return self._extract_html_content(html_content, filename)
        except Exception as e:
            print(f"Error processing HTML {filename}: {e}")
            raise
    
    def _process_html_bytes(self, file_bytes: bytes, filename: str) -> List[DocumentChunk]:
        """Extract text from HTML bytes"""
        try:
            html_content = file_bytes.decode('utf-8')
            return self._extract_html_content(html_content, filename)
        except Exception as e:
            print(f"Error processing HTML bytes for {filename}: {e}")
            raise
    
    def _extract_html_content(self, html_content: str, filename: str) -> List[DocumentChunk]:
        """Extract clean text from HTML"""
        soup = BeautifulSoup(html_content, 'lxml')
        
        # Remove script and style elements
        for element in soup(['script', 'style', 'nav', 'footer', 'header']):
            element.decompose()
        
        chunks = []
        current_section = None
        
        # Extract text with structure
        for element in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'li', 'td']):
            text = element.get_text(strip=True)
            if not text:
                continue
            
            # Check if it's a heading
            if element.name.startswith('h'):
                # Save previous section
                if current_section:
                    chunks.extend(self._chunk_text(
                        current_section['text'],
                        metadata={
                            'filename': filename,
                            'format': 'HTML',
                            'section': current_section['title']
                        },
                        section=current_section['title']
                    ))
                
                # Start new section
                current_section = {'title': text, 'text': ''}
            elif current_section is not None:
                current_section['text'] += text + '\n'
            else:
                # No section yet, add to general content
                chunks.extend(self._chunk_text(
                    text,
                    metadata={
                        'filename': filename,
                        'format': 'HTML'
                    }
                ))
        
        # Save last section
        if current_section and current_section['text']:
            chunks.extend(self._chunk_text(
                current_section['text'],
                metadata={
                    'filename': filename,
                    'format': 'HTML',
                    'section': current_section['title']
                },
                section=current_section['title']
            ))
        
        return chunks
    
    def _process_txt(self, file_path: str, filename: str) -> List[DocumentChunk]:
        """Extract text from plain text file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            return self._chunk_text(
                text,
                metadata={
                    'filename': filename,
                    'format': 'TXT'
                }
            )
        except Exception as e:
            print(f"Error processing TXT {filename}: {e}")
            raise
    
    def _process_txt_bytes(self, file_bytes: bytes, filename: str) -> List[DocumentChunk]:
        """Extract text from plain text bytes"""
        try:
            text = file_bytes.decode('utf-8')
            return self._chunk_text(
                text,
                metadata={
                    'filename': filename,
                    'format': 'TXT'
                }
            )
        except Exception as e:
            print(f"Error processing TXT bytes for {filename}: {e}")
            raise
    
    def _chunk_text(
        self,
        text: str,
        metadata: Dict[str, Any],
        page_number: Optional[int] = None,
        section: Optional[str] = None
    ) -> List[DocumentChunk]:
        """
        Split text into overlapping chunks
        
        Uses sentence boundaries when possible to avoid breaking mid-sentence
        """
        if not text or not text.strip():
            return []
        
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # If text is smaller than chunk size, return as single chunk
        if len(text) <= self.chunk_size:
            return [DocumentChunk(
                content=text,
                metadata=metadata,
                page_number=page_number,
                section=section
            )]
        
        chunks = []
        start = 0
        
        while start < len(text):
            # Calculate end position
            end = start + self.chunk_size
            
            # If this is not the last chunk, try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings (. ! ?) within reasonable range
                search_start = max(start, end - 200)
                search_text = text[search_start:end + 100]
                
                # Find last sentence ending
                matches = list(re.finditer(r'[.!?]\s+', search_text))
                if matches:
                    last_match = matches[-1]
                    end = search_start + last_match.end()
            
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(DocumentChunk(
                    content=chunk_text,
                    metadata={**metadata, 'chunk_index': len(chunks)},
                    page_number=page_number,
                    section=section
                ))
            
            # Move start position with overlap
            start = end - self.chunk_overlap
        
        return chunks


def extract_text_from_file(file_path: str, filename: str) -> str:
    """
    Convenience function to extract all text from a file
    
    Args:
        file_path: Path to the file
        filename: Original filename
        
    Returns:
        Extracted text as a single string
    """
    processor = DocumentProcessor()
    chunks = processor.process_file(file_path, filename)
    return '\n\n'.join(chunk.content for chunk in chunks)


def extract_text_from_bytes(file_bytes: bytes, filename: str) -> str:
    """
    Convenience function to extract all text from bytes
    
    Args:
        file_bytes: File content as bytes
        filename: Original filename
        
    Returns:
        Extracted text as a single string
    """
    processor = DocumentProcessor()
    chunks = processor.process_bytes(file_bytes, filename)
    return '\n\n'.join(chunk.content for chunk in chunks)
