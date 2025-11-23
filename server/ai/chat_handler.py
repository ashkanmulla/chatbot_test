#!/usr/bin/env python3
"""
Enhanced Chat Handler with Ollama + RAG + Web Search
CEO Chatbot: Fast responses + ZERO hallucination
"""

import sys
import json
import os
from typing import List, Dict, Optional

# Try to import requests for Ollama API calls
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print(json.dumps({"warning": "requests library not installed - Ollama features disabled"}), file=sys.stderr, flush=True)

# Fast-path responses for common greetings (instant, no AI needed)
FAST_RESPONSES = {
    "hi": "Hello! I'm your CEO Analytics Chatbot. I can help you analyze your Excel data with 100% accuracy - all numbers come directly from your database. What would you like to know?",
    "hello": "Hi there! I'm ready to provide exact insights from your data. What business question can I help you answer?",
    "hey": "Hey! I'm your data analyst. Upload Excel files and ask me anything - I'll show you the exact SQL queries I use.",
    "good morning": "Good morning! Ready to dive into your business data. What metrics would you like to review?",
    "good afternoon": "Good afternoon! Let's analyze your data. What insights are you looking for?",
    "good evening": "Good evening! I'm here to help with data-driven decisions. What would you like to explore?",
    "thanks": "You're welcome! Feel free to ask any data questions.",
    "thank you": "My pleasure! I'm here whenever you need data insights.",
    "ok": "Great! Let me know if you need anything else.",
    "okay": "Perfect! I'm ready when you have more questions.",
}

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

def stream_ollama_response(prompt: str, model: str = "llama3.2:latest", timeout: int = 30):
    """Stream response from Ollama with timeout"""
    # Check if requests library is available
    if not REQUESTS_AVAILABLE:
        error_msg = "⚠️ Python 'requests' library not installed. To enable AI responses:\n\n1. Install: pip install requests\n2. Or run in Docker where dependencies are pre-installed\n\nSee DOCKER_SETUP_GUIDE.md for detailed instructions."
        yield error_msg
        return
    
    try:
        # Read Ollama base URL from environment (Docker: http://ollama:11434, Local: http://localhost:11434)
        ollama_host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
        url = f"{ollama_host}/api/generate"
        
        data = {
            "model": model,
            "prompt": prompt,
            "stream": True,
            "options": {
                "temperature": 0.3,  # Lower = more factual, less creative (CEO needs facts!)
                "num_predict": 1024,  # Shorter = faster responses (CEO wants concise answers)
                "top_p": 0.9,
                "top_k": 40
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
                        # Only yield non-empty chunks
                        if chunk_text:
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

def detect_needs_sql(message: str) -> bool:
    """Detect if message requires SQL database query"""
    sql_indicators = [
        "revenue", "sales", "profit", "budget", "expense", "cost",
        "trend", "variance", "performance", "analysis", "metric",
        "compare", "breakdown", "total", "average", "sum",
        "month", "quarter", "year", "period", "department",
        "product", "category", "region", "customer"
    ]
    return any(indicator in message.lower() for indicator in sql_indicators)

def execute_sql_query_with_reasoning(message: str) -> Optional[Dict]:
    """
    Execute SQL queries with detailed reasoning steps
    
    Note: In Replit environment, actual SQL execution requires uploaded Excel data.
    For local/Docker deployment, this connects to SQLite with processed data.
    
    Returns None if no data is available (triggers hard stop downstream).
    """
    # For now, return None to trigger the hard stop
    # This ensures CEO chatbot NEVER hallucinates when no data exists
    # 
    # When Excel files are uploaded and processed into SQLite,
    # this function will query the actual database tables
    return None

def is_simple_greeting(message: str) -> Optional[str]:
    """Check if message is a simple greeting and return fast response"""
    clean_msg = message.strip().lower()
    
    # Remove punctuation for matching
    clean_msg = clean_msg.rstrip('!?.,')
    
    # Check for exact matches
    if clean_msg in FAST_RESPONSES:
        return FAST_RESPONSES[clean_msg]
    
    # Check for variations
    if clean_msg in ["hi there", "hello there", "hey there"]:
        return FAST_RESPONSES["hello"]
    
    return None

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Missing message parameter"}), flush=True)
        sys.exit(1)
    
    message = sys.argv[1]
    model = sys.argv[2] if len(sys.argv) > 2 else "llama3.2:latest"
    conversation_history_json = sys.argv[3] if len(sys.argv) > 3 else "[]"
    user_id = sys.argv[4] if len(sys.argv) > 4 else None
    force_web_search = sys.argv[5] == "1" if len(sys.argv) > 5 else False
    
    # 🔍 DEBUG: Log model name for troubleshooting 404 errors
    print(json.dumps({
        "debug": f"chat_handler.py received model: {model}",
        "step_type": "initialization"
    }), file=sys.stderr, flush=True)
    
    # Parse conversation history from JSON
    try:
        conversation_history = json.loads(conversation_history_json)
    except json.JSONDecodeError:
        conversation_history = []
    
    # 🚀 FAST-PATH: Instant responses for greetings (no AI needed!)
    fast_response = is_simple_greeting(message)
    if fast_response:
        print(json.dumps({"chunk": fast_response}), flush=True)
        return
    
    # Check if message needs SQL database query
    sql_context = ""
    needs_sql = detect_needs_sql(message)
    
    if needs_sql:
        print(json.dumps({
            "reasoning": "💾 Query requires database access - preparing SQL queries...",
            "step_type": "sql_detected"
        }), flush=True)
        
        sql_results = execute_sql_query_with_reasoning(message)
        if sql_results and sql_results.get("results"):
            # Format SQL results for LLM
            sql_context_parts = ["\n📊 Database Query Results:\n"]
            for res in sql_results["results"]:
                if res["success"]:
                    trace = res["trace"]
                    results_data = res["results"]
                    sql_context_parts.append(f"\nQuery: {trace['query']}")
                    sql_context_parts.append(f"Purpose: {trace['purpose']}")
                    sql_context_parts.append(f"Rows returned: {trace['row_count']}")
                    sql_context_parts.append(f"Columns: {', '.join(trace['columns'])}")
                    sql_context_parts.append(f"Data: {json.dumps(results_data['rows'], indent=2)}\n")
            
            sql_context = "\n".join(sql_context_parts)
        else:
            # 🛑 HARD STOP: Query needs SQL but no data available - refuse to proceed
            print(json.dumps({
                "reasoning": "❌ No database data available for this query",
                "step_type": "sql_unavailable"
            }), flush=True)
            
            deterministic_msg = (
                "I need data to answer this question, but no database results are available.\n\n"
                "To get accurate insights:\n"
                "1. Upload your Excel files using the '+' button → 'Upload Document'\n"
                "2. Wait for processing to complete\n"
                "3. Ask your question again\n\n"
                "I only provide answers based on your actual data - no estimates or guesses."
            )
            print(json.dumps({"chunk": deterministic_msg}), flush=True)
            return
    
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
    
    # Add system instructions (STRICT CEO chatbot rules)
    prompt_parts.append("You are CEO Chatbot, an intelligent AI assistant that answers both general questions and provides data-driven business analysis.")
    prompt_parts.append("\n🎯 CRITICAL RULES:")
    prompt_parts.append("1. For GENERAL KNOWLEDGE questions (e.g., 'what is Python', 'explain AI') - answer using your knowledge normally")
    prompt_parts.append("2. For BUSINESS/DATA questions (e.g., revenue, sales, metrics) - ONLY use database results provided above")
    prompt_parts.append("3. NEVER INVENT NUMBERS - ALL business numbers MUST come from database query results")
    prompt_parts.append("4. If database shows revenue=$2,500,000 - use EXACTLY $2,500,000 (not ~$2.5M or approximately)")
    prompt_parts.append("5. Be CONCISE - provide clear, factual answers\n")
    
    prompt_parts.append("\n📊 CHART GENERATION:")
    prompt_parts.append("When data is numerical or comparative, create interactive charts using JSON format:")
    prompt_parts.append('```json\n{"type": "bar", "title": "Title", "data": [{"name": "A", "value": 10}], "xKey": "name", "yKey": "value"}\n```')
    prompt_parts.append("Available types: 'bar' (comparisons), 'line' (trends), 'pie' (proportions)")
    prompt_parts.append("Always include data, title, and appropriate keys.\n")
    
    if sql_context:
        prompt_parts.append(sql_context)
        prompt_parts.append("\n⚠️ IMPORTANT: Use ONLY the numbers from the database results above. Do not calculate or estimate.")
    
    if conv_context:
        prompt_parts.append(f"\nPrevious conversation:\n{conv_context}\n")
    
    if doc_context:
        prompt_parts.append(f"{doc_context}\n")
        prompt_parts.append("Please answer the user's question based on the retrieved documents above. Cite sources using [1], [2], etc.")
    
    if web_context:
        prompt_parts.append(f"Web search results:\n{web_context}")
    
    prompt_parts.append(f"\nUser: {message}\nAssistant:")
    
    prompt = "\n".join(prompt_parts)
    
    # Emit reasoning: Generating response
    print(json.dumps({
        "reasoning": "🤖 Generating response using Ollama model...",
        "step_type": "llm_generation"
    }), flush=True)
    
    # Stream response from Ollama
    for chunk in stream_ollama_response(prompt, model):
        print(json.dumps({"chunk": chunk}), flush=True)

if __name__ == "__main__":
    main()
