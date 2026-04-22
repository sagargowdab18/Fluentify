from typing import Dict, Any
from config import CONFIDENCE_THRESHOLD, SIMPLE_INTENTS, logger
from ml.classifier import classifier_instance

class Router:
    @staticmethod
    def route_input(text: str) -> Dict[str, Any]:
        """
        Routes the user input.
        Returns a dict containing the intent, confidence, and where it was routed.
        """
        # Ensure model is ready
        if not classifier_instance.model:
            classifier_instance.load()
            
        intent, confidence = classifier_instance.predict(text)
        
        # Routing logic
        routed_to = "llm"
        
        # If it's a known simple intent and confidence is high enough, we handle it without LLM
        if intent in SIMPLE_INTENTS and confidence >= CONFIDENCE_THRESHOLD:
            routed_to = "ml"
            
        logger.info(f"Routing '{text}' -> Intent: {intent} (Conf: {confidence:.2f}) -> {routed_to.upper()}")
        
        return {
            "intent": intent,
            "confidence": confidence,
            "routed_to": routed_to
        }
