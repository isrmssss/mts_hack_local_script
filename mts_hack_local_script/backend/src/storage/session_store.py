from typing import List, Dict, Optional
import uuid
import json
from datetime import datetime

class SessionStore:
    """Session and message persistence"""
    
    def __init__(self, db_manager = None):
        self._db = db_manager
    
    @property
    def db(self):
        if self._db is None:
            from .db_manager import DbManager
            from ..config import config
            self._db = DbManager(config.DATABASE_PATH)
        return self._db
    
    @property
    def base_path(self) -> str:
        from ..config import config
        return config.PROJECT_BASE_PATH
    
    def create_session(self, project_path: str) -> str:
        session_id = str(uuid.uuid4())
        self.db.execute(
            "INSERT INTO sessions (id, project_path, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (session_id, project_path, datetime.now(), datetime.now())
        )
        return session_id
    
    def save_message(self, session_id: str, message: Dict) -> str:
        message_id = str(uuid.uuid4())
        self.db.execute(
            "INSERT INTO messages (id, session_id, sender, content, code, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
            (message_id, session_id, message["sender"], message["content"], message.get("code"), datetime.now())
        )
        return message_id
    
    def save_plan(self, session_id: str, plan: Dict) -> str:
        plan_id = str(uuid.uuid4())
        self.db.execute(
            "INSERT INTO plans (id, session_id, plan_json, original_prompt, created_at) VALUES (?, ?, ?, ?, ?)",
            (plan_id, session_id, json.dumps(plan["plan_content"]), plan["original_prompt"], datetime.now())
        )
        return plan_id
    
    def get_plan(self, plan_id: str) -> Optional[Dict]:
        rows = self.db.query("SELECT plan_json, original_prompt FROM plans WHERE id = ?", (plan_id,))
        if not rows:
            return None
        row = rows[0]
        return {"plan_content": json.loads(row["plan_json"]), "original_prompt": row["original_prompt"]}
    
    def get_session_history(self, session_id: str) -> List[Dict]:
        rows = self.db.query(
            "SELECT * FROM messages WHERE session_id = ? ORDER BY timestamp ASC",
            (session_id,)
        )
        return [dict(row) for row in rows]
    
    def save_build(self, session_id: str, build: Dict) -> str:
        build_id = str(uuid.uuid4())
        self.db.execute(
            "INSERT INTO builds (id, plan_id, code, status, created_at) VALUES (?, ?, ?, ?, ?)",
            (build_id, build.get("plan_id", ""), build.get("code", ""), build.get("status", "success"), datetime.now())
        )
        return build_id
    
    def get_messages(self, session_id: str) -> List[Dict]:
        return self.get_session_history(session_id)
    
    def clear_messages(self, session_id: str) -> bool:
        try:
            self.db.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
            return True
        except Exception:
            return False