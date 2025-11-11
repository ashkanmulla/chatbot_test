"""
RAG (Retrieval Augmented Generation) chain using LangChain concepts
"""
from typing import List, Optional
from .ollama_client import OllamaClient
from .vector_store import FAISSVectorStore
from .embeddings import EmbeddingGenerator

class RAGChain:
    def __init__(
        self,
        ollama_client: OllamaClient,
        vector_store: FAISSVectorStore,
        embedding_generator: EmbeddingGenerator,
        top_k: int = 3
    ):
        self.ollama = ollama_client
        self.vector_store = vector_store
        self.embedder = embedding_generator
        self.top_k = top_k
        self.conversation_history = []
    
    def add_documents(self, documents: List[str], metadata: Optional[List[dict]] = None):
        """Add documents to the vector store"""
        embeddings = self.embedder.generate_embeddings(documents)
        self.vector_store.add_documents(documents, embeddings, metadata)
    
    def query(self, question: str, use_rag: bool = True) -> str:
        """
        Query the RAG system
        
        Args:
            question: User question
            use_rag: Whether to use retrieval augmentation
            
        Returns:
            Response string
        """
        context_docs = []
        
        if use_rag and self.vector_store.get_stats()['total_documents'] > 0:
            # Generate embedding for question
            question_embedding = self.embedder.generate_embeddings([question])[0]
            
            # Retrieve relevant documents
            results = self.vector_store.search(question_embedding, k=self.top_k)
            context_docs = [doc for doc, _, _ in results]
        
        # Build prompt with context
        prompt = self._build_prompt(question, context_docs)
        
        # Get response from Ollama
        full_response = ""
        for chunk in self.ollama.chat(prompt, stream=True):
            full_response += chunk
        
        # Store in conversation history
        self.conversation_history.append({
            "question": question,
            "answer": full_response,
            "context": context_docs
        })
        
        return full_response
    
    def stream_query(self, question: str, use_rag: bool = True):
        """
        Stream query response
        
        Yields response chunks
        """
        context_docs = []
        
        if use_rag and self.vector_store.get_stats()['total_documents'] > 0:
            # Generate embedding for question
            question_embedding = self.embedder.generate_embeddings([question])[0]
            
            # Retrieve relevant documents
            results = self.vector_store.search(question_embedding, k=self.top_k)
            context_docs = [doc for doc, _, _ in results]
        
        # Build prompt with context
        prompt = self._build_prompt(question, context_docs)
        
        # Stream response from Ollama
        full_response = ""
        for chunk in self.ollama.chat(prompt, stream=True):
            full_response += chunk
            yield chunk
        
        # Store in conversation history
        self.conversation_history.append({
            "question": question,
            "answer": full_response,
            "context": context_docs
        })
    
    def _build_prompt(self, question: str, context_docs: List[str]) -> str:
        """Build prompt with context"""
        if context_docs:
            context_str = "\n\n".join([f"Document {i+1}:\n{doc}" for i, doc in enumerate(context_docs)])
            prompt = f"""You are a helpful AI assistant. Use the following context to answer the question.

Context:
{context_str}

Question: {question}

Answer based on the context above. If the context doesn't contain relevant information, say so and provide a general answer."""
        else:
            prompt = f"""You are a helpful AI assistant. Answer the following question:

Question: {question}"""
        
        return prompt
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_history(self) -> List[dict]:
        """Get conversation history"""
        return self.conversation_history
