"""
FAISS vector store for document embeddings and retrieval
"""
import numpy as np
import faiss
from typing import List, Tuple, Optional
import pickle
import os

class FAISSVectorStore:
    def __init__(self, embedding_dim: int = 384, index_path: str = "data/faiss_index"):
        self.embedding_dim = embedding_dim
        self.index_path = index_path
        self.index = None
        self.documents = []
        self.metadata = []
        
        # Create index directory if it doesn't exist
        os.makedirs(os.path.dirname(index_path), exist_ok=True)
        
        # Initialize or load index
        self.load_index()
    
    def create_index(self):
        """Create a new FAISS index"""
        # Using L2 distance (Euclidean)
        self.index = faiss.IndexFlatL2(self.embedding_dim)
        self.documents = []
        self.metadata = []
    
    def add_documents(
        self,
        documents: List[str],
        embeddings: np.ndarray,
        metadata: Optional[List[dict]] = None
    ):
        """
        Add documents with their embeddings to the index
        
        Args:
            documents: List of document texts
            embeddings: NumPy array of shape (n_docs, embedding_dim)
            metadata: Optional list of metadata dicts for each document
        """
        if self.index is None:
            self.create_index()
        
        # Ensure embeddings are float32
        embeddings = embeddings.astype('float32')
        
        # Add to FAISS index
        self.index.add(embeddings)
        
        # Store documents and metadata
        self.documents.extend(documents)
        if metadata:
            self.metadata.extend(metadata)
        else:
            self.metadata.extend([{}] * len(documents))
        
        # Save index
        self.save_index()
    
    def search(
        self,
        query_embedding: np.ndarray,
        k: int = 5
    ) -> List[Tuple[str, float, dict]]:
        """
        Search for similar documents
        
        Args:
            query_embedding: Query embedding vector
            k: Number of results to return
            
        Returns:
            List of tuples (document, distance, metadata)
        """
        if self.index is None or self.index.ntotal == 0:
            return []
        
        # Ensure query is float32 and 2D
        query_embedding = query_embedding.astype('float32').reshape(1, -1)
        
        # Search
        distances, indices = self.index.search(query_embedding, min(k, self.index.ntotal))
        
        # Collect results
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.documents):
                results.append((
                    self.documents[idx],
                    float(dist),
                    self.metadata[idx]
                ))
        
        return results
    
    def save_index(self):
        """Save index and metadata to disk"""
        if self.index is not None:
            faiss.write_index(self.index, f"{self.index_path}.index")
            
            with open(f"{self.index_path}.pkl", 'wb') as f:
                pickle.dump({
                    'documents': self.documents,
                    'metadata': self.metadata,
                    'embedding_dim': self.embedding_dim
                }, f)
    
    def load_index(self):
        """Load index and metadata from disk"""
        index_file = f"{self.index_path}.index"
        pkl_file = f"{self.index_path}.pkl"
        
        if os.path.exists(index_file) and os.path.exists(pkl_file):
            try:
                self.index = faiss.read_index(index_file)
                
                with open(pkl_file, 'rb') as f:
                    data = pickle.load(f)
                    self.documents = data['documents']
                    self.metadata = data['metadata']
                    self.embedding_dim = data['embedding_dim']
            except Exception as e:
                print(f"Error loading index: {e}")
                self.create_index()
        else:
            self.create_index()
    
    def clear(self):
        """Clear all documents from the index"""
        self.create_index()
        self.save_index()
    
    def get_stats(self) -> dict:
        """Get statistics about the vector store"""
        return {
            'total_documents': len(self.documents),
            'embedding_dimension': self.embedding_dim,
            'index_size': self.index.ntotal if self.index else 0
        }
