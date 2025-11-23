"""
FAISS vector store for document embeddings and retrieval
Enhanced with Ollama embeddings and DocumentChunk support
"""
import sys
import numpy as np
import faiss
from typing import List, Tuple, Optional, Dict, Any
import pickle
import os
import requests
from dataclasses import dataclass, asdict


@dataclass
class SearchResult:
    """Represents a search result with score and metadata"""
    content: str
    score: float
    metadata: Dict[str, Any]
    page_number: Optional[int] = None
    section: Optional[str] = None


class OllamaEmbeddings:
    """Generate embeddings using Ollama's API"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "nomic-embed-text"):
        """
        Initialize Ollama embeddings
        
        Args:
            base_url: Ollama API base URL (overridden by OLLAMA_HOST env var)
            model: Model to use for embeddings (nomic-embed-text recommended)
        """
        # Prefer environment variable (Docker: http://ollama:11434, Local: http://localhost:11434)
        env_host = os.environ.get("OLLAMA_HOST")
        if env_host:
            self.base_url = env_host.rstrip("/")
        else:
            self.base_url = base_url.rstrip("/")
        
        self.model = model
        self.embedding_dim = None
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for a single text"""
        try:
            response = requests.post(
                f"{self.base_url}/api/embeddings",
                json={"model": self.model, "prompt": text},
                timeout=30
            )
            response.raise_for_status()
            
            embedding = response.json()["embedding"]
            embedding_array = np.array(embedding, dtype=np.float32)
            
            if self.embedding_dim is None:
                self.embedding_dim = len(embedding_array)
            
            return embedding_array
        
        except Exception as e:
            print(f"Ollama embedding error: {e}")
            if self.embedding_dim is None:
                self.embedding_dim = 768
            return np.zeros(self.embedding_dim, dtype=np.float32)
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for multiple texts"""
        embeddings = [self.generate_embedding(text) for text in texts]
        return np.array(embeddings, dtype=np.float32)


class FAISSVectorStore:
    def __init__(self, embedding_dim: Optional[int] = None, index_path: str = "data/faiss_index"):
        self.embedding_dim = embedding_dim  # Can be None, will be auto-detected
        self.index_path = index_path
        self.index = None
        self.documents = []
        self.metadata = []
        
        # Create index directory if it doesn't exist
        os.makedirs(os.path.dirname(index_path), exist_ok=True)
        
        # Initialize or load index
        self.load_index()
    
    def create_index(self, dimension: Optional[int] = None):
        """
        Create a new FAISS index
        
        Args:
            dimension: Embedding dimension (if None, uses self.embedding_dim)
        """
        if dimension is not None:
            self.embedding_dim = dimension
        
        if self.embedding_dim is None:
            raise ValueError("Cannot create index without knowing embedding dimension")
        
        # Using L2 distance (Euclidean)
        self.index = faiss.IndexFlatL2(self.embedding_dim)
        self.documents = []
        self.metadata = []
        print(f"Created FAISS index with dimension {self.embedding_dim}")
    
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
        if len(embeddings) == 0:
            return
        
        # Ensure embeddings are float32
        embeddings = embeddings.astype('float32')
        
        # Auto-detect dimension from embeddings
        actual_dim = embeddings.shape[1]
        
        # Create or recreate index if needed
        if self.index is None:
            print(f"Creating new index with dimension {actual_dim}")
            self.create_index(actual_dim)
        elif self.embedding_dim != actual_dim:
            print(f"Dimension mismatch! Index: {self.embedding_dim}, Embeddings: {actual_dim}")
            print(f"Recreating index with new dimension {actual_dim}")
            # Recreate index with new dimension
            self.create_index(actual_dim)
        
        # Add to FAISS index
        self.index.add(embeddings)
        
        # Store documents and metadata
        self.documents.extend(documents)
        if metadata:
            self.metadata.extend(metadata)
        else:
            self.metadata.extend([{}] * len(documents))
        
        print(f"Added {len(documents)} documents. Total: {len(self.documents)}")
        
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
                print(f"Loaded FAISS index with {len(self.documents)} documents, dim={self.embedding_dim}", file=sys.stderr)
            except Exception as e:
                print(f"Error loading index: {e}", file=sys.stderr)
                # Don't create index yet - wait until we have embeddings
                self.index = None
                self.documents = []
                self.metadata = []
        else:
            # No existing index - will be created on first add_documents()
            print("No existing FAISS index found - will create on first use", file=sys.stderr)
    
    def clear(self):
        """Clear all documents from the index"""
        self.index = None
        self.documents = []
        self.metadata = []
        # Don't create new index - will be created on next add_documents()
        # Remove saved files if they exist
        if os.path.exists(f"{self.index_path}.index"):
            os.remove(f"{self.index_path}.index")
        if os.path.exists(f"{self.index_path}.pkl"):
            os.remove(f"{self.index_path}.pkl")
    
    def get_stats(self) -> dict:
        """Get statistics about the vector store"""
        return {
            'total_documents': len(self.documents),
            'embedding_dimension': self.embedding_dim,
            'index_size': self.index.ntotal if self.index else 0
        }
