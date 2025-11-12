#!/usr/bin/env python3
"""
Process uploaded documents and add them to the RAG system
"""

import sys
import json
import os

def process_files_with_documents(file_documents: list, user_id: str = None) -> dict:
    """
    Process uploaded files and return structured chunk data for database persistence
    
    Args:
        file_documents: List of {documentId, filePath, filename} dicts
        user_id: User ID for multi-tenant isolation
        
    Returns:
        dict with chunks data and processing results
    """
    try:
        # Import processors
        sys.path.insert(0, os.path.dirname(__file__))
        from document_processor import process_document
        from zip_processor import process_zip
        from hybrid_search import get_hybrid_search
        
        # Get hybrid search engine with user isolation
        search_engine = get_hybrid_search(user_id=user_id)
        
        results = {
            'success': True,
            'total_files': len(file_documents),
            'processed_files': 0,
            'chunks_by_document': {},  # documentId -> list of chunks
            'errors': []
        }
        
        for file_doc in file_documents:
            document_id = file_doc['documentId']
            file_path = file_doc['filePath']
            filename = file_doc['filename']
            
            try:
                # Check if file is ZIP
                if file_path.lower().endswith('.zip'):
                    # For ZIP files, we need to handle multiple documents
                    # For now, skip ZIP in this refactor - will handle separately
                    results['errors'].append({
                        'file': file_path,
                        'error': 'ZIP files not yet supported in new pipeline'
                    })
                    continue
                    
                # Process single document
                chunks = process_document(file_path)
                
                if chunks:
                    # Prepare chunk data for database
                    chunk_list = []
                    
                    # Update chunk metadata with document_id and user_id for isolation
                    for idx, chunk in enumerate(chunks):
                        # Add document ID and user ID to chunk metadata
                        chunk.metadata['document_id'] = document_id
                        chunk.metadata['user_id'] = user_id
                        
                        # Prepare chunk for database persistence
                        chunk_data = {
                            'documentId': document_id,
                            'chunkIndex': idx,
                            'content': chunk.content,
                            'metadata': chunk.metadata
                        }
                        chunk_list.append(chunk_data)
                    
                    # Add DocumentChunk objects to search engine
                    search_engine.add_documents(chunks)
                    
                    # Store chunks for database persistence
                    results['chunks_by_document'][document_id] = chunk_list
                    results['processed_files'] += 1
                    
            except Exception as e:
                results['errors'].append({
                    'file': file_path,
                    'document_id': document_id,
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
        print(json.dumps({'error': 'Missing file documents parameter'}), flush=True)
        sys.exit(1)
    
    # Parse file documents from command line
    try:
        file_documents = json.loads(sys.argv[1])
        user_id = sys.argv[2] if len(sys.argv) > 2 else None
    except json.JSONDecodeError:
        print(json.dumps({'error': 'Invalid JSON file documents'}), flush=True)
        sys.exit(1)
    
    # Process files with document IDs
    result = process_files_with_documents(file_documents, user_id)
    
    # Output result as JSON
    print(json.dumps(result), flush=True)

if __name__ == "__main__":
    main()
