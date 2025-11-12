#!/usr/bin/env python3
"""
Process uploaded documents and add them to the RAG system
"""

import sys
import json
import os

def process_files(file_paths: list, user_id: str = None) -> dict:
    """
    Process uploaded files and add them to the RAG system
    
    Args:
        file_paths: List of file paths to process
        user_id: Optional user ID for multi-tenant support
        
    Returns:
        dict with processing results
    """
    try:
        # Import processors
        sys.path.insert(0, os.path.dirname(__file__))
        from document_processor import process_document
        from zip_processor import process_zip
        from hybrid_search import get_hybrid_search
        
        # Get hybrid search engine
        search_engine = get_hybrid_search()
        
        results = {
            'success': True,
            'total_files': len(file_paths),
            'processed_files': 0,
            'total_chunks': 0,
            'errors': []
        }
        
        for file_path in file_paths:
            try:
                # Check if file is ZIP
                if file_path.lower().endswith('.zip'):
                    # Process ZIP file
                    extracted_files = process_zip(file_path)
                    
                    # Process each extracted file
                    for extracted_file in extracted_files:
                        try:
                            chunks = process_document(extracted_file)
                            
                            # Add chunks to search engine
                            if chunks:
                                search_engine.add_documents([c.content for c in chunks],
                                                          [c.metadata for c in chunks])
                                results['total_chunks'] += len(chunks)
                                results['processed_files'] += 1
                                
                        except Exception as e:
                            results['errors'].append({
                                'file': extracted_file,
                                'error': str(e)
                            })
                else:
                    # Process single document
                    chunks = process_document(file_path)
                    
                    # Add chunks to search engine
                    if chunks:
                        search_engine.add_documents([c.content for c in chunks],
                                                  [c.metadata for c in chunks])
                        results['total_chunks'] += len(chunks)
                        results['processed_files'] += 1
                        
            except Exception as e:
                results['errors'].append({
                    'file': file_path,
                    'error': str(e)
                })
        
        return results
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def main():
    """Command-line interface"""
    if len(sys.argv) < 2:
        print(json.dumps({'error': 'Missing file paths parameter'}), flush=True)
        sys.exit(1)
    
    # Parse file paths from command line
    try:
        file_paths = json.loads(sys.argv[1])
        user_id = sys.argv[2] if len(sys.argv) > 2 else None
    except json.JSONDecodeError:
        print(json.dumps({'error': 'Invalid JSON file paths'}), flush=True)
        sys.exit(1)
    
    # Process files
    result = process_files(file_paths, user_id)
    
    # Output result
    print(json.dumps(result), flush=True)

if __name__ == "__main__":
    main()
