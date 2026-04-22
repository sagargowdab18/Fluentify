import re
import string

def preprocess_text(text: str) -> str:
    """
    Normalizes text for the ML classifier.
    - Lowercases
    - Strips punctuation
    - Removes extra whitespace
    """
    if not text:
        return ""
    
    # Lowercase
    text = text.lower()
    
    # Remove punctuation
    text = text.translate(str.maketrans("", "", string.punctuation))
    
    # Remove extra whitespace
    text = " ".join(text.split())
    
    return text
