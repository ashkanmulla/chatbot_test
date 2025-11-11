#!/usr/bin/env python3
"""
Enhanced Chat Handler with Ollama + RAG + Web Search
"""

import sys
import json

def should_use_web_search(query: str) -> bool:
    """Determine if web search is needed"""
    search_indicators = [
        "latest", "current", "recent", "news", "today",
        "what's happening", "update", "now", "2024", "2025"
    ]
    return any(indicator in query.lower() for indicator in search_indicators)

def generate_reasoning_steps(query: str, use_web: bool, use_rag: bool):
    """Generate reasoning steps for the user"""
    steps = []
    
    if use_web:
        steps.append("🔍 Searching web for latest information...")
    
    if use_rag:
        steps.append("📖 Retrieving relevant documents from knowledge base...")
    
    steps.append("🧩 Analyzing and generating response...")
    
    return steps

def stream_ollama_response(prompt: str, model: str = "llama3.2"):
    """Stream response from Ollama"""
    try:
        import requests
        
        url = "http://localhost:11434/api/generate"
        data = {
            "model": model,
            "prompt": prompt,
            "stream": True
        }
        
        response = requests.post(url, json=data, stream=True)
        
        for line in response.iter_lines():
            if line:
                try:
                    chunk_data = json.loads(line)
                    if "response" in chunk_data:
                        yield chunk_data["response"]
                except json.JSONDecodeError:
                    continue
                    
    except Exception as e:
        yield f"Error: {str(e)}"

def main():
    if len(sys.argv) < 2:
        print("Usage: python chat_handler.py <message> [model]")
        sys.exit(1)
    
    message = sys.argv[1]
    model = sys.argv[2] if len(sys.argv) > 2 else "llama3.2"
    
    # Determine if we need web search or RAG
    use_web = should_use_web_search(message)
    use_rag = False  # Will be enhanced with vector store
    
    # Generate and send reasoning steps
    reasoning_steps = generate_reasoning_steps(message, use_web, use_rag)
    for step in reasoning_steps:
        print(json.dumps({"reasoning": step}), flush=True)
    
    # Build context from web search if needed
    context = ""
    if use_web:
        try:
            from web_search_tool import search_web, format_search_results
            search_results = search_web(message, max_results=3)
            if search_results:
                context = format_search_results(search_results) + "\n\n"
        except Exception as e:
            print(f"Warning: Web search failed: {e}", file=sys.stderr)
    
    # Build prompt
    if context:
        prompt = f"""{context}Based on the above information, please answer the following question:

{message}

Answer:"""
    else:
        prompt = message
    
    # Stream response from Ollama
    try:
        for chunk in stream_ollama_response(prompt, model):
            print(chunk, end="", flush=True)
    except Exception as e:
        print(f"\n⚠️ Ollama connection failed. Please ensure Ollama is running: ollama serve\n\nTo enable AI responses:\n1. Install Ollama from https://ollama.ai\n2. Run: ollama serve\n3. Pull model: ollama pull {model}\n\nError: {str(e)}", flush=True)

if __name__ == "__main__":
    main()
