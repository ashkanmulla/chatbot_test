#!/usr/bin/env python3
"""
Simple chat handler that interfaces with Ollama
This is called by the Node.js server
"""
import sys
import json

def main():
    if len(sys.argv) < 2:
        print("Error: No message provided", file=sys.stderr)
        sys.exit(1)
    
    message = sys.argv[1]
    
    try:
        import requests
        
        # Call Ollama API
        url = "http://localhost:11434/api/generate"
        payload = {
            "model": "llama3.2",
            "prompt": message,
            "stream": True
        }
        
        response = requests.post(url, json=payload, stream=True)
        response.raise_for_status()
        
        for line in response.iter_lines():
            if line:
                try:
                    chunk = json.loads(line)
                    if "response" in chunk:
                        print(chunk["response"], end='', flush=True)
                except json.JSONDecodeError:
                    continue
                    
    except Exception as e:
        # Fallback response if Ollama is not available
        fallback_message = f"I'm a demo response. To enable full Ollama integration, please install Ollama (https://ollama.ai) and run 'ollama pull llama3.2'. Your question was: {message}"
        print(fallback_message, flush=True)

if __name__ == "__main__":
    main()
