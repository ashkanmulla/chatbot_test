#!/usr/bin/env python3
"""
Web Search Tool using DuckDuckGo
Free web search integration for LangChain
"""

import sys
import json

def search_web(query: str, max_results: int = 5):
    """
    Search the web using DuckDuckGo
    
    Args:
        query: Search query string
        max_results: Maximum number of results to return
        
    Returns:
        List of search results with title, snippet, and link
    """
    try:
        from duckduckgo_search import DDGS
        
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            
        formatted_results = []
        for result in results:
            formatted_results.append({
                "title": result.get("title", ""),
                "snippet": result.get("body", ""),
                "link": result.get("href", "")
            })
            
        return formatted_results
    except ImportError:
        print("Warning: duckduckgo-search not installed", file=sys.stderr)
        return []
    except Exception as e:
        print(f"Search error: {e}", file=sys.stderr)
        return []

def format_search_results(results):
    """Format search results as a context string"""
    if not results:
        return "No web search results found."
    
    context = "Web Search Results:\n\n"
    for i, result in enumerate(results, 1):
        context += f"{i}. {result['title']}\n"
        context += f"   {result['snippet']}\n"
        context += f"   Source: {result['link']}\n\n"
    
    return context

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python web_search_tool.py <query>")
        sys.exit(1)
    
    query = " ".join(sys.argv[1:])
    results = search_web(query)
    print(json.dumps(results, indent=2))
