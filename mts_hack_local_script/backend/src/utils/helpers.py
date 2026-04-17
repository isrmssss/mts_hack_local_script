import uuid
from datetime import datetime

def generate_id() -> str:
    return str(uuid.uuid4())

def format_timestamp() -> str:
    return datetime.now().isoformat()

def truncate(text: str, max_length: int, suffix: str = "...") -> str:
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix