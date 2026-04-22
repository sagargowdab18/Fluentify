import json
from typing import Dict, Any, List, Optional
from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL, OPENAI_MAX_TOKENS, OPENAI_TEMPERATURE, OPENAI_TIMEOUT, logger

class LLMClient:
    def __init__(self):
        self.api_key = OPENAI_API_KEY
        self.client = OpenAI(api_key=self.api_key, base_url=OPENAI_BASE_URL, timeout=OPENAI_TIMEOUT) if self.api_key and self.api_key != "your_actual_key_here" else None

    def is_configured(self) -> bool:
        """Check if we have a valid key configured."""
        return self.client is not None

    def generate_chat(self, messages: List[Dict[str, str]], system_prompt: str) -> str:
        """Generates a conversational response (plain text)."""
        if not self.is_configured():
            logger.warning("Mocking LLM response - API key missing.")
            return "I'm having a moment and can't use my brain right now! Let's just practice casually. How was your day?"

        payload = [{"role": "system", "content": system_prompt}] + messages
        try:
            response = self.client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=payload,
                max_tokens=OPENAI_MAX_TOKENS,
                temperature=OPENAI_TEMPERATURE
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"LLM Chat Error: {e}")
            return f"Oops! I encountered an API error: {e}"

    def generate_structured(self, user_prompt: str, system_prompt: str) -> Dict[str, Any]:
        """Generates structured JSON using normal completions + JSON parsing."""
        if not self.is_configured():
            return {"error": "LLM not configured"}

        payload = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            response = self.client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=payload,
                max_tokens=OPENAI_MAX_TOKENS,
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content.strip()
            
            # Clean possible markdown formatting
            if content.startswith("```json"): content = content[7:]
            if content.startswith("```"): content = content[3:]
            if content.endswith("```"): content = content[:-3]
            
            return json.loads(content.strip())
        except Exception as e:
            logger.error(f"LLM Structured Error: {e}")
            return {"error": str(e)}

llm_client = LLMClient()
