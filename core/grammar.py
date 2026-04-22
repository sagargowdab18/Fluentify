from typing import Dict, Any
from llm.client import llm_client
from llm.prompts import GRAMMAR_EVALUATOR_PROMPT

def check_grammar(text: str) -> Dict[str, Any]:
    """
    Analyzes a user's text for grammatical errors.
    Returns structured JSON.
    """
    if len(text.split()) < 2:
        # Don't check tiny fragments like "hi" or "ok"
        return {
            "has_errors": False,
            "corrected": "",
            "explanation": "",
            "better_alternative": ""
        }
        
    result = llm_client.generate_structured(text, GRAMMAR_EVALUATOR_PROMPT)
    
    if "error" in result:
        # Fallback if API fails or mocked
        return {
            "has_errors": False,
            "corrected": "",
            "explanation": "",
            "better_alternative": ""
        }
        
    return result
