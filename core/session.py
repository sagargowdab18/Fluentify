import time
import uuid
from typing import Dict, List, Any
from config import MAX_HISTORY_TURNS, SESSION_TIMEOUT_MINUTES, DEFAULT_MODE, DEFAULT_DIFFICULTY

class SessionManager:
    def __init__(self):
        # Maps session_id -> session_data
        self.sessions: Dict[str, Dict[str, Any]] = {}
        
    def _create_session(self, session_id: str) -> Dict[str, Any]:
        session_data = {
            "id": session_id,
            "mode": DEFAULT_MODE,
            "difficulty": DEFAULT_DIFFICULTY,
            "history": [], # list of {"role": "...", "content": "..."}
            "last_active": time.time(),
            "interview_scores": [],
        }
        self.sessions[session_id] = session_data
        return session_data

    def get_or_create(self, session_id: str = None) -> str:
        """Returns a valid session_id."""
        if not session_id:
            session_id = str(uuid.uuid4())
            
        if session_id not in self.sessions:
            self._create_session(session_id)
            
        # Update last active
        self.sessions[session_id]["last_active"] = time.time()
        return session_id

    def get_session(self, session_id: str) -> Dict[str, Any]:
        """Returns session data, creating if missing."""
        session_id = self.get_or_create(session_id)
        return self.sessions[session_id]

    def add_turn(self, session_id: str, role: str, content: str):
        """Adds a message to the session history, respecting MAX_HISTORY_TURNS."""
        session = self.get_session(session_id)
        session["history"].append({"role": role, "content": content})
        
        # Enforce max length constraint (each turn is usually user+assistant, we keep MAX_HISTORY_TURNS of each)
        max_messages = MAX_HISTORY_TURNS * 2
        if len(session["history"]) > max_messages:
            session["history"] = session["history"][-max_messages:]

    def get_history(self, session_id: str) -> List[Dict[str, str]]:
        return self.get_session(session_id)["history"]

    def set_mode(self, session_id: str, mode: str):
        session = self.get_session(session_id)
        if mode in ["casual", "interview"]:
            session["mode"] = mode
            # Could clear history or keep context
            
    def add_interview_score(self, session_id: str, scores: Dict[str, int]):
        session = self.get_session(session_id)
        session["interview_scores"].append(scores)

    def cleanup_old_sessions(self):
        """Removes sessions older than SESSION_TIMEOUT_MINUTES."""
        now = time.time()
        timeout_seconds = SESSION_TIMEOUT_MINUTES * 60
        to_delete = [
            sid for sid, data in self.sessions.items() 
            if (now - data["last_active"]) > timeout_seconds
        ]
        for sid in to_delete:
            del self.sessions[sid]

session_manager = SessionManager()
