#!/usr/bin/env python3
"""
Enhanced Chat Handler with Ollama + RAG + Web Search + Conversation Memory
"""

import sys
import json
import os
from typing import List, Dict

# Conversation buffer memory (stored in-memory, can be replaced with database)
conversation_history: Dict[str, List[Dict[str, str]]] = {}

def should_use_web_search(query: str) -> bool:
    """Determine if web search is needed"""
    search_indicators = [
        "latest", "current", "recent", "news", "today",
        "what's happening", "update", "now", "2024", "2025",
        "weather", "stock", "price"
    ]
    return any(indicator in query.lower() for indicator in search_indicators)

def get_conversation_context(conversation_id: str, max_history: int = 10) -> str:
    """Get conversation history for context"""
    if conversation_id not in conversation_history:
        return ""
    
    history = conversation_history[conversation_id][-max_history:]
    context_parts = []
    
    for msg in history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        if role == "user":
            context_parts.append(f"User: {content}")
        else:
            context_parts.append(f"Assistant: {content}")
    
    return "\n".join(context_parts) if context_parts else ""

def add_to_conversation(conversation_id: str, role: str, content: str):
    """Add message to conversation history"""
    if conversation_id not in conversation_history:
        conversation_history[conversation_id] = []
    
    conversation_history[conversation_id].append({
        "role": role,
        "content": content
    })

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
    conversation_id = sys.argv[3] if len(sys.argv) > 3 else "default"
    
    # Determine if we need web search
    use_web = should_use_web_search(message)
    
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
    
    # Get conversation history
    conv_context = get_conversation_context(conversation_id)
    
    # Build complete prompt with context
    prompt_parts = []
    
    if conv_context:
        prompt_parts.append(f"Previous conversation:\n{conv_context}\n")
    
    if web_context:
        prompt_parts.append(f"Web search results:\n{web_context}")
    
    prompt_parts.append(f"User: {message}\nAssistant:")
    
    prompt = "\n".join(prompt_parts)
    
    # Add user message to history
    add_to_conversation(conversation_id, "user", message)
    
    # Stream response from Ollama
    full_response = ""
    for chunk in stream_ollama_response(prompt, model):
        full_response += chunk
        print(json.dumps({"chunk": chunk}), flush=True)
    
    # Add assistant response to history
    if full_response and not full_response.startswith("⚠️"):
        add_to_conversation(conversation_id, "assistant", full_response)

if __name__ == "__main__":
    main()
