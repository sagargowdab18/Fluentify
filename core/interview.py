from typing import Dict, Any
from llm.client import llm_client
from llm.prompts import INTERVIEW_MODE_PROMPT_EVALUATOR
from config import logger

def evaluate_interview_answer(question: str, answer: str) -> Dict[str, Any]:
    """
    Evaluates an answer against the interview question.
    Returns structured JSON with scores.
    """
    if len(answer.split()) < 3:
        # Too short to evaluate properly
        return {
            "scores": {
                "grammar": 5,
                "clarity": 5,
                "confidence": 3,
                "overall": 4
            },
            "feedback": "Your answer is very short. In an interview, try to explain your reasoning or provide an example context.",
            "improved_answer": f"While short answers are okay, something like 'Yes, I can elaborate...' is much stronger."
        }

    prompt_text = f"Question: {question}\nUser's Answer: {answer}"
    result = llm_client.generate_structured(prompt_text, INTERVIEW_MODE_PROMPT_EVALUATOR)

    if "error" in result:
        logger.warning(f"Failed to generate structured logic. Error: {result['error']}")
        return {
            "scores": {"grammar": 7, "clarity": 7, "confidence": 7, "overall": 7},
            "feedback": "Good attempt! Make sure to expand further next time.",
            "improved_answer": "This is a great structure you can build on."
        }
        
    return result
