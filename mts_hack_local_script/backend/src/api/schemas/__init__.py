from pydantic import BaseModel

class ChatMessage(BaseModel):
    id: str
    session_id: str
    sender: str
    content: str
    code: str = None
    timestamp: str

class Session(BaseModel):
    id: str
    project_path: str
    created_at: str

class Plan(BaseModel):
    id: str
    session_id: str
    plan_json: str
    original_prompt: str

__all__ = ["ChatMessage", "Session", "Plan"]