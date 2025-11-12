"""
Hybrid Search
Combines FAISS vector similarity search with BM25 keyword search for better retrieval
"""

import re
from typing import List, Dict, Any, Optional, Tuple
from rank_bm25 import BM25Okapi
from dataclasses import dataclass

from .document_processor import DocumentChunk
from .vector_store import SearchResult, FAISSVectorStore, OllamaEmbeddings


@dataclass
class HybridSearchResult:
    """Result from hybrid search with combined score"""
    content: str
    vector_score: float
    keyword_score: float
    combined_score: float
    metadata: Dict[str, Any]
    page_number: Optional[int] = None
    section: Optional[str] = None


class BM25Search:
    """BM25 keyword search for lexical matching"""
    
    def __init__(self):
        """Initialize BM25 search"""
        self.bm25: Optional[BM25Okapi] = None
        self.chunks: List[DocumentChunk] = []
        self.tokenized_corpus: List[List[str]] = []
    
    def add_documents(self, chunks: List[DocumentChunk]) -> None:
        """
        Add document chunks to BM25 index
        
        Args:
            chunks: List of DocumentChunk objects
        """
        if not chunks:
            return
        
        # Tokenize documents
        new_tokenized = [self._tokenize(chunk.content) for chunk in chunks]
        
        # Update corpus
        self.chunks.extend(chunks)
        self.tokenized_corpus.extend(new_tokenized)
        
        # Rebuild BM25 index
        self.bm25 = BM25Okapi(self.tokenized_corpus)
        
        print(f"BM25 index now contains {len(self.chunks)} chunks")
    
    def search(self, query: str, top_k: int = 5) -> List[SearchResult]:
        """
        Search using BM25
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of SearchResult objects with BM25 scores
        """
        if self.bm25 is None or len(self.chunks) == 0:
            return []
        
        # Tokenize query
        tokenized_query = self._tokenize(query)
        
        # Get BM25 scores
        scores = self.bm25.get_scores(tokenized_query)
        
        # Get top-k indices
        top_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )[:top_k]
        
        # Build results
        results = []
        for idx in top_indices:
            chunk = self.chunks[idx]
            results.append(SearchResult(
                content=chunk.content,
                score=float(scores[idx]),
                metadata=chunk.metadata,
                page_number=chunk.page_number,
                section=chunk.section
            ))
        
        return results
    
    def clear(self) -> None:
        """Clear BM25 index"""
        self.bm25 = None
        self.chunks = []
        self.tokenized_corpus = []
    
    def _tokenize(self, text: str) -> List[str]:
        """
        Tokenize text for BM25
        
        Simple word tokenization with lowercasing and basic normalization
        """
        # Lowercase
        text = text.lower()
        
        # Split on non-alphanumeric
        tokens = re.findall(r'\b\w+\b', text)
        
        return tokens


class HybridSearchEngine:
    """Combines vector and keyword search for optimal retrieval"""
    
    def __init__(
        self,
        vector_store: Optional[FAISSVectorStore] = None,
        bm25_search: Optional[BM25Search] = None,
        vector_weight: float = 0.7,
        keyword_weight: float = 0.3
    ):
        """
        Initialize hybrid search engine
        
        Args:
            vector_store: FAISS vector store instance
            bm25_search: BM25 search instance
            vector_weight: Weight for vector search scores (0-1)
            keyword_weight: Weight for keyword search scores (0-1)
        """
        self.vector_store = vector_store or FAISSVectorStore()
        self.bm25_search = bm25_search or BM25Search()
        self.vector_weight = vector_weight
        self.keyword_weight = keyword_weight
    
    def add_documents(self, chunks: List[DocumentChunk]) -> None:
        """
        Add documents to both vector and keyword indexes
        
        Args:
            chunks: List of DocumentChunk objects
        """
        if not chunks:
            return
        
        print(f"Adding {len(chunks)} chunks to hybrid search...")
        
        # Add to vector store (with Ollama embeddings)
        embeddings_engine = OllamaEmbeddings()
        texts = [chunk.content for chunk in chunks]
        embeddings = embeddings_engine.generate_embeddings(texts)
        
        # Prepare metadata - PRESERVE all metadata including user_id and document_id
        metadata = [
            {
                **chunk.metadata,  # Keep all existing metadata
                'page': chunk.page_number,
                'section': chunk.section
            }
            for chunk in chunks
        ]
        
        self.vector_store.add_documents(texts, embeddings, metadata)
        
        # Add to BM25
        self.bm25_search.add_documents(chunks)
        
        print("Hybrid search engine updated successfully")
    
    def search(
        self,
        query: str,
        top_k: int = 5,
        use_hybrid: bool = True,
        user_id: Optional[str] = None
    ) -> List[HybridSearchResult]:
        """
        Search using hybrid approach
        
        Args:
            query: Search query
            top_k: Number of results to return
            use_hybrid: If True, combine vector and keyword. If False, use vector only.
            user_id: Optional user ID to filter results (multi-tenant isolation)
            
        Returns:
            List of HybridSearchResult objects filtered by user_id if provided
        """
        if not use_hybrid:
            # Vector search only
            results = self._vector_search_only(query, top_k * 3)  # Get more for filtering
        else:
            # Get vector search results
            embeddings_engine = OllamaEmbeddings()
            query_embedding = embeddings_engine.generate_embedding(query)
            vector_results = self.vector_store.search(query_embedding, top_k * 3)  # Get more for fusion & filtering
            
            # Get keyword search results
            keyword_results = self.bm25_search.search(query, top_k * 3)
            
            # Combine results using reciprocal rank fusion
            results = self._reciprocal_rank_fusion(
                vector_results,
                keyword_results,
                top_k * 3  # More results before filtering
            )
        
        # Filter by user_id if provided (multi-tenant isolation)
        if user_id:
            results = [r for r in results if r.metadata.get('user_id') == user_id]
        
        # Return top_k after filtering
        return results[:top_k]
    
    def _vector_search_only(self, query: str, top_k: int) -> List[HybridSearchResult]:
        """Vector search only (fallback)"""
        embeddings_engine = OllamaEmbeddings()
        query_embedding = embeddings_engine.generate_embedding(query)
        vector_results = self.vector_store.search(query_embedding, top_k)
        
        # Convert to HybridSearchResult
        hybrid_results = []
        for result in vector_results:
            doc, score, metadata = result
            hybrid_results.append(HybridSearchResult(
                content=doc,
                vector_score=score,
                keyword_score=0.0,
                combined_score=score,
                metadata=metadata,
                page_number=metadata.get('page'),
                section=metadata.get('section')
            ))
        
        return hybrid_results
    
    def _reciprocal_rank_fusion(
        self,
        vector_results: List[Tuple],
        keyword_results: List[SearchResult],
        top_k: int
    ) -> List[HybridSearchResult]:
        """
        Combine results using Reciprocal Rank Fusion (RRF)
        
        RRF Formula: score(d) = sum(1 / (k + rank(d)))
        where k is a constant (typically 60)
        """
        k_constant = 60
        fusion_scores: Dict[str, Dict] = {}
        
        # Process vector results
        for rank, result in enumerate(vector_results, start=1):
            doc, score, metadata = result
            doc_key = doc[:100]  # Use first 100 chars as key
            
            if doc_key not in fusion_scores:
                fusion_scores[doc_key] = {
                    'content': doc,
                    'vector_score': 0.0,
                    'keyword_score': 0.0,
                    'vector_rank': float('inf'),
                    'keyword_rank': float('inf'),
                    'metadata': metadata
                }
            
            fusion_scores[doc_key]['vector_score'] = score
            fusion_scores[doc_key]['vector_rank'] = rank
        
        # Process keyword results
        for rank, result in enumerate(keyword_results, start=1):
            doc_key = result.content[:100]
            
            if doc_key not in fusion_scores:
                fusion_scores[doc_key] = {
                    'content': result.content,
                    'vector_score': 0.0,
                    'keyword_score': 0.0,
                    'vector_rank': float('inf'),
                    'keyword_rank': float('inf'),
                    'metadata': result.metadata
                }
            
            fusion_scores[doc_key]['keyword_score'] = result.score
            fusion_scores[doc_key]['keyword_rank'] = rank
        
        # Calculate RRF scores
        for doc_key in fusion_scores:
            vector_rank = fusion_scores[doc_key]['vector_rank']
            keyword_rank = fusion_scores[doc_key]['keyword_rank']
            
            rrf_score = (
                self.vector_weight / (k_constant + vector_rank) +
                self.keyword_weight / (k_constant + keyword_rank)
            )
            
            fusion_scores[doc_key]['combined_score'] = rrf_score
        
        # Sort by combined score
        sorted_results = sorted(
            fusion_scores.values(),
            key=lambda x: x['combined_score'],
            reverse=True
        )[:top_k]
        
        # Convert to HybridSearchResult
        hybrid_results = []
        for result in sorted_results:
            hybrid_results.append(HybridSearchResult(
                content=result['content'],
                vector_score=result['vector_score'],
                keyword_score=result['keyword_score'],
                combined_score=result['combined_score'],
                metadata=result['metadata'],
                page_number=result['metadata'].get('page'),
                section=result['metadata'].get('section')
            ))
        
        return hybrid_results
    
    def clear(self) -> None:
        """Clear both indexes"""
        self.vector_store.clear()
        self.bm25_search.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics from both indexes"""
        vector_stats = self.vector_store.get_stats()
        return {
            **vector_stats,
            'bm25_chunks': len(self.bm25_search.chunks),
            'search_mode': 'hybrid',
            'vector_weight': self.vector_weight,
            'keyword_weight': self.keyword_weight
        }


# Global hybrid search instance
_global_hybrid_search: Optional[HybridSearchEngine] = None


def get_hybrid_search(user_id: Optional[str] = None) -> HybridSearchEngine:
    """
    Get or create the global hybrid search instance
    
    Args:
        user_id: Optional user ID for multi-tenant filtering (stored in metadata)
    
    Note: Currently uses a shared index with user_id in metadata.
    For production, consider per-user indices for better isolation.
    """
    global _global_hybrid_search
    if _global_hybrid_search is None:
        _global_hybrid_search = HybridSearchEngine()
    return _global_hybrid_search


def search_hybrid(query: str, top_k: int = 5) -> List[HybridSearchResult]:
    """
    Convenience function for hybrid search
    
    Args:
        query: Search query
        top_k: Number of results
        
    Returns:
        List of HybridSearchResult objects
    """
    engine = get_hybrid_search()
    return engine.search(query, top_k)
