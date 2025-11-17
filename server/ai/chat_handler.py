#!/usr/bin/env python3
"""
Enhanced Chat Handler with Ollama + RAG + Web Search
"""

import sys
import json
import os
from typing import List, Dict, Optional

def should_use_web_search(query: str) -> bool:
    """Determine if web search is needed"""
    search_indicators = [
        "latest", "current", "recent", "news", "today",
        "what's happening", "update", "now", "2024", "2025",
        "weather", "stock", "price"
    ]
    return any(indicator in query.lower() for indicator in search_indicators)

def search_documents(query: str, user_id: Optional[str] = None, top_k: int = 5) -> Optional[str]:
    """
    Search uploaded documents using hybrid RAG with user isolation
    
    Args:
        query: Search query
        user_id: User ID for multi-tenant filtering
        top_k: Number of results
    
    Returns formatted context string with citations, or None if no documents
    """
    try:
        # Import hybrid search engine
        sys.path.insert(0, os.path.dirname(__file__))
        from hybrid_search import get_hybrid_search
        
        # Get hybrid search engine
        search_engine = get_hybrid_search()
        
        # Check if there are any documents
        stats = search_engine.get_stats()
        if stats['total_documents'] == 0:
            return None
        
        # Perform hybrid search with user filtering
        results = search_engine.search(query, top_k=top_k, use_hybrid=True, user_id=user_id)
        
        if not results:
            return None
        
        # Format results with citations
        context_parts = ["Retrieved information from uploaded documents:\n"]
        
        for idx, result in enumerate(results, start=1):
            # Extract metadata
            filename = result.metadata.get('filename', 'Unknown')
            page = result.metadata.get('page')
            section = result.section
            
            # Build citation
            citation_parts = [f"[{idx}]", filename]
            if page:
                citation_parts.append(f"page {page}")
            if section:
                citation_parts.append(f"section '{section}'")
            citation = " - ".join(citation_parts)
            
            # Add content with citation
            context_parts.append(f"\n{citation}:")
            context_parts.append(f"{result.content}\n")
        
        return "\n".join(context_parts)
    
    except ImportError as e:
        print(json.dumps({"warning": f"RAG import failed: {str(e)}"}), file=sys.stderr, flush=True)
        return None
    except Exception as e:
        print(json.dumps({"warning": f"Document search failed: {str(e)}"}), file=sys.stderr, flush=True)
        return None

def format_conversation_context(history: List[Dict]) -> str:
    """Format conversation history into context string"""
    if not history:
        return ""
    
    context_parts = []
    for msg in history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        if role == "user":
            context_parts.append(f"User: {content}")
        else:
            context_parts.append(f"Assistant: {content}")
    
    return "\n".join(context_parts) if context_parts else ""

def stream_ollama_response(prompt: str, model: str = "llama3.2", timeout: int = 30):
    """Stream response from Ollama with timeout"""
    try:
        import requests
        
        url = "http://localhost:11434/api/generate"
        data = {
            "model": model,
            "prompt": prompt,
            "stream": True,
            "options": {
                "temperature": 0.7,
                "num_predict": 2048
            }
        }
        
        response = requests.post(url, json=data, stream=True, timeout=timeout)
        response.raise_for_status()
        
        full_response = ""
        for line in response.iter_lines():
            if line:
                try:
                    chunk_data = json.loads(line)
                    if "response" in chunk_data:
                        chunk_text = chunk_data["response"]
                        full_response += chunk_text
                        yield chunk_text
                    
                    if chunk_data.get("done", False):
                        break
                        
                except json.JSONDecodeError:
                    continue
        
        return full_response
                    
    except requests.exceptions.ConnectionError:
        error_msg = "⚠️ Ollama connection failed. To enable AI responses:\n\n1. Install Ollama from https://ollama.ai\n2. Run: ollama serve\n3. Pull a model: ollama pull llama3.2\n4. Restart this application\n\nSee README.md for detailed setup instructions."
        yield error_msg
    except requests.exceptions.Timeout:
        yield "⚠️ Request timed out. Ollama might be processing a large model. Try a smaller model like 'phi3'."
    except Exception as e:
        yield f"⚠️ Error: {str(e)}"

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Missing message parameter"}), flush=True)
        sys.exit(1)
    
    message = sys.argv[1]
    model = sys.argv[2] if len(sys.argv) > 2 else "llama3.2"
    conversation_history_json = sys.argv[3] if len(sys.argv) > 3 else "[]"
    user_id = sys.argv[4] if len(sys.argv) > 4 else None
    force_web_search = sys.argv[5] == "1" if len(sys.argv) > 5 else False
    
    # Parse conversation history from JSON
    try:
        conversation_history = json.loads(conversation_history_json)
    except json.JSONDecodeError:
        conversation_history = []
    
    # Search uploaded documents (RAG) with user isolation
    doc_context = search_documents(message, user_id=user_id, top_k=5)
    
    # Determine if we need web search (forced by user or auto-detected)
    use_web = force_web_search or should_use_web_search(message)
    
    # Build context from web search if needed
    web_context = ""
    if use_web:
        try:
            from web_search_tool import search_web, format_search_results
            search_results = search_web(message, max_results=3)
            if search_results:
                web_context = format_search_results(search_results) + "\n\n"
        except Exception as e:
            print(json.dumps({"warning": f"Web search failed: {str(e)}"}), file=sys.stderr, flush=True)
    
    # Format conversation context
    conv_context = format_conversation_context(conversation_history)
    
    # Build complete prompt with context
    prompt_parts = []
    
    # Add system instructions for chart generation
    prompt_parts.append("You are CEO Chatbot, an AI assistant with visualization capabilities.")
    prompt_parts.append("\n📊 CHART GENERATION:")
    prompt_parts.append("When data is numerical or comparative, create interactive charts using JSON format:")
    prompt_parts.append('```json\n{"type": "bar", "title": "Title", "data": [{"name": "A", "value": 10}], "xKey": "name", "yKey": "value"}\n```')
    prompt_parts.append("Available types: 'bar' (comparisons), 'line' (trends), 'pie' (proportions)")
    prompt_parts.append("Always include data, title, and appropriate keys.\n")
    
    if conv_context:
        prompt_parts.append(f"Previous conversation:\n{conv_context}\n")
    
    if doc_context:
        prompt_parts.append(f"{doc_context}\n")
        prompt_parts.append("Please answer the user's question based on the retrieved documents above. Cite sources using [1], [2], etc.")
    
    if web_context:
        prompt_parts.append(f"Web search results:\n{web_context}")
    
    prompt_parts.append(f"\nUser: {message}\nAssistant:")
    
    prompt = "\n".join(prompt_parts)
    
    # Stream response from Ollama
    for chunk in stream_ollama_response(prompt, model):
        print(json.dumps({"chunk": chunk}), flush=True)

if __name__ == "__main__":
    main()
