"""
RAG (Retrieval-Augmented Generation) Tool
Retrieve relevant documents and context
"""
from typing import List, Dict


class RAGTool:
    """
    Tool for document retrieval using vector store
    """
    
    def __init__(self, vector_store):
        self.vector_store = vector_store
    
    def add_documents(self, documents: List[str], metadata: List[Dict] = None):
        """
        Add documents to vector store
        
        TODO: Implement document embedding and storage
        TODO: Support chunking for long documents
        TODO: Store metadata for filtering
        """
        raise NotImplementedError("TODO: Implement document addition")
    
    def search(
        self,
        query: str,
        top_k: int = 5,
        filters: Dict = None
    ) -> List[Dict]:
        """
        Search for relevant documents
        
        Args:
            query: Search query (will be embedded)
            top_k: Number of results to return
            filters: Metadata filters (e.g., {"category": "definitions"})
        
        Returns:
            List of {content, metadata, score}
        
        TODO: Implement semantic search
        TODO: Support hybrid search (keyword + vector)
        TODO: Rerank results for relevance
        """
        raise NotImplementedError("TODO: Implement document search")
    
    def get_context(self, query: str, max_tokens: int = 2000) -> str:
        """
        Get formatted context for LLM prompt
        
        TODO: Retrieve relevant docs
        TODO: Format nicely for prompt
        TODO: Truncate to max_tokens
        """
        raise NotImplementedError("TODO: Implement context retrieval")
