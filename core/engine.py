import threading
from typing import Dict, Any
from core.session import session_manager
from core.grammar import check_grammar
from core.interview import evaluate_interview_answer
from llm.client import llm_client
from ml.router import Router
from llm.prompts import CASUAL_MODE_PROMPT

class FluentifyEngine:
    def process_message(self, session_id: str, message: str, input_source: str = "text") -> Dict[str, Any]:
        """
        Main orchestration endpoint.
        1. Routes the intent
        2. Evaluates grammar
        3. Maintains session
        4. Generates response based on Mode and Route
        """
        # Ensure session exists
        session_id = session_manager.get_or_create(session_id)
        session = session_manager.get_session(session_id)
        mode = session.get("mode", "casual")

        # Create basic response wrapper
        result = {
            "intent": "unknown",
            "confidence": 0.0,
            "routed_to": "llm",
            "mode": mode,
            "input_source": input_source,
            "grammar": {"has_errors": False, "corrected": "", "explanation": "", "better_alternative": ""},
            "response": ""
        }

        # Background task simulation for Grammar to not block primary routing (Actually synchronous here for reliability, but conceptual)
        grammar_result = check_grammar(message)
        result["grammar"] = grammar_result

        # Route via ML 
        route_decision = Router.route_input(message)
        result["intent"] = route_decision["intent"]
        result["confidence"] = route_decision["confidence"]
        result["routed_to"] = route_decision["routed_to"]
        
        # Add user message to history
        session_manager.add_turn(session_id, "user", message)

        # Generate response based on routing
        if route_decision["routed_to"] == "ml":
            response = self._handle_simple_intent(route_decision["intent"], session_id)
            result["response"] = response
        else:
            # Complex logic -> LLM
            if mode == "casual":
                history = session_manager.get_history(session_id)
                llm_response = llm_client.generate_chat(history, CASUAL_MODE_PROMPT)
                result["response"] = llm_response
            elif mode == "interview":
                # Special evaluation if we assume last response from us was a question
                # To simplify implementation in this method, we evaluate it directly
                # In a real scenario, we track the 'last_question_asked' in the session.
                
                # Mock last question for now:
                last_question = "Tell me about a time you faced a challenge." 
                if len(session_manager.get_history(session_id)) >= 2:
                    last_q = session_manager.get_history(session_id)[-2]["content"]
                    if "?" in last_q: last_question = last_q
                    
                eval_res = evaluate_interview_answer(last_question, message)
                result["interview_evaluation"] = eval_res
                
                # Still need a fallback response from the LLM coach
                history = session_manager.get_history(session_id)
                coach_prompt = "You're an interview coach. Give a short, encouraging follow-up to their answer based on this context, then ask exactly ONE new interview question."
                llm_response = llm_client.generate_chat(history, coach_prompt)
                result["response"] = llm_response

        # Add assistant response to history
        session_manager.add_turn(session_id, "assistant", result["response"])

        return result

    def _handle_simple_intent(self, intent: str, session_id: str) -> str:
        """Handler for known, simple ML intents."""
        match intent:
            case "greeting":
                return "Hi there! I'm Fluentify. How are you doing today? We can practice chatting or do an interview!"
            case "farewell":
                return "Goodbye! It was great practicing with you. See you next time!"
            case "help":
                return "I'm your English tutor! You can type or use the mic to speak. We can have a casual chat, or you can say 'Switch to interview mode'."
            case "mode_switch":
                current_mode = session_manager.get_session(session_id)["mode"]
                new_mode = "interview" if current_mode == "casual" else "casual"
                session_manager.set_mode(session_id, new_mode)
                return f"Got it! We've switched to {new_mode} mode. What should we talk about next?"
            case _:
                return "I heard you, let's keep talking!"

engine = FluentifyEngine()
