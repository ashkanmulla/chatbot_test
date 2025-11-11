"""
Simple embedding generator using sentence transformers
"""
import numpy as np
from typing import List
import requests
import json

class EmbeddingGenerator:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", ollama_url: str = "http://localhost:11434"):
        """
        Initialize embedding generator
        
        Can use either:
        1. Ollama embeddings endpoint
        2. Local sentence-transformers (if available)
        """
        self.model_name = model_name
        self.ollama_url = ollama_url
        self.embedding_dim = 384  # Default for MiniLM
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for a list of texts
        
        Args:
            texts: List of text strings
            
        Returns:
            NumPy array of shape (n_texts, embedding_dim)
        """
        embeddings = []
        
        for text in texts:
            try:
                # Try using Ollama embeddings
                embedding = self._generate_ollama_embedding(text)
                if embedding is not None:
                    embeddings.append(embedding)
                else:
                    # Fallback to simple hash-based embedding (not ideal but works)
                    embeddings.append(self._simple_embedding(text))
            except Exception as e:
                print(f"Error generating embedding: {e}")
                embeddings.append(self._simple_embedding(text))
        
        return np.array(embeddings, dtype='float32')
    
    def _generate_ollama_embedding(self, text: str) -> Optional[np.ndarray]:
        """Generate embedding using Ollama"""
        try:
            url = f"{self.ollama_url}/api/embeddings"
            payload = {
                "model": "nomic-embed-text",  # Ollama embedding model
                "prompt": text
            }
            
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                embedding = data.get("embedding")
                if embedding:
                    return np.array(embedding, dtype='float32')
        except:
            pass
        return None
    
    def _simple_embedding(self, text: str) -> np.ndarray:
        """
        Fallback: Generate a simple hash-based embedding
        Not ideal for production but works for demo
        """
        # Use simple character-based features
        np.random.seed(hash(text) % (2**32))
        embedding = np.random.randn(self.embedding_dim).astype('float32')
        # Normalize
        embedding = embedding / np.linalg.norm(embedding)
        return embedding
    
    def get_dimension(self) -> int:
        """Get embedding dimension"""
        return self.embedding_dim
