from pydantic import BaseModel
from typing import Optional

class InputValidators:
    """Input validation helpers"""
    
    @staticmethod
    def is_valid_uuid(value: str) -> bool:
        import uuid
        try:
            uuid.UUID(value)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def is_valid_mode(mode: str) -> bool:
        return mode in ["plan", "build", "quick"]
    
    @staticmethod
    def is_valid_prompt(prompt: str, max_length: int = 5000) -> bool:
        return bool(prompt and len(prompt) <= max_length and len(prompt) > 0)