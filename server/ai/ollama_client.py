"""
Ollama client for LLM interactions
"""
import requests
import json
from typing import Generator, Optional

class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.model = "llama3.2"  # Default model
    
    def chat(
        self,
        message: str,
        context: Optional[list] = None,
        stream: bool = True
    ) -> Generator[str, None, None]:
        """
        Send a chat message to Ollama and stream the response
        """
        url = f"{self.base_url}/api/generate"
        
        payload = {
            "model": self.model,
            "prompt": message,
            "stream": stream
        }
        
        if context:
            payload["context"] = context
        
        try:
            response = requests.post(url, json=payload, stream=stream)
            response.raise_for_status()
            
            if stream:
                for line in response.iter_lines():
                    if line:
                        try:
                            chunk = json.loads(line)
                            if "response" in chunk:
                                yield chunk["response"]
                        except json.JSONDecodeError:
                            continue
            else:
                data = response.json()
                yield data.get("response", "")
                
        except requests.exceptions.RequestException as e:
            yield f"Error connecting to Ollama: {str(e)}"
    
    def set_model(self, model: str):
        """Set the Ollama model to use"""
        self.model = model
    
    def check_health(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except:
            return False
