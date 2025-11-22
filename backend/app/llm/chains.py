"""
LangChain Chains
Define reusable LangChain chains for various tasks
"""
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_community.llms import Ollama

from app.config import settings


class QuestionClassifierChain:
    """
    Chain to classify CEO questions by intent
    """
    
    def __init__(self):
        # TODO: Initialize Ollama LLM
        # TODO: Define prompt template
        # TODO: Create chain
        pass
    
    def classify(self, question: str) -> str:
        """
        Classify question intent
        
        TODO: Implement classification
        """
        raise NotImplementedError("TODO: Implement question classification chain")


class SQLGeneratorChain:
    """
    Chain to generate SQL from natural language
    """
    
    def __init__(self):
        # TODO: Use SQL-specific model
        # TODO: Include database schema in prompt
        # TODO: Add few-shot examples
        pass
    
    def generate_sql(self, question: str, schema: str) -> str:
        """
        Generate SQL query
        
        TODO: Implement SQL generation
        """
        raise NotImplementedError("TODO: Implement SQL generation chain")


class InsightGeneratorChain:
    """
    Chain to generate proactive insights from data
    """
    
    def __init__(self):
        # TODO: Use reasoning model
        # TODO: Define insight generation prompt
        pass
    
    def generate_insight(self, data_summary: Dict) -> str:
        """
        Generate insight from data
        
        TODO: Implement insight generation
        """
        raise NotImplementedError("TODO: Implement insight generation chain")


# TODO: Add more chains:
# - RAGChain (for document retrieval + generation)
# - RecommendationChain (for suggesting actions)
# - ExplanationChain (for explaining results)
