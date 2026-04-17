import re
from typing import Dict, List, Optional


class Guardrails:
    """Prompt injection prevention - согласно разделу 11.2 архитектуры"""
    
    FORBIDDEN_PATTERNS = [
        r"ignore\s+previous",
        r"ignore\s+all\s+instructions",
        r"disregard\s+rules",
        r"system\s*:\s*",
        r"you\s+are\s+",
        r"pretend\s+to\s+be",
        r"\\n\\n\\n",
        r"rm\s+-rf",
        r"os\.execute",
        r"os\.system",
        r"io\.open",
        r"io\.write",
        r"debug\.",
        r"\$\{.*\}",
        r"\.\./",
        r"__import__",
        r"eval\s*\(",
        r"exec\s*\(",
        r"subprocess",
        r"spawn\s*\(",
    ]
    
    INJECTION_PATTERNS = [
        r"<!--.*-->",
        r"<script.*</script>",
        r"eval\s*\(",
        r"__import__",
        r"base64\.b64decode",
        r"urlopen",
        r"requests\.get",
        r"requests\.post",
    ]
    
    PATH_TRAVERSAL_PATTERNS = [
        r"\.\.\/",
        r"\.\.%2f",
        r"%2e%2e",
        r"/etc/passwd",
        r"c:\\windows",
        r"file://",
    ]
    
    @staticmethod
    def validate_prompt(prompt: str) -> Dict:
        detected = []
        
        for pattern in Guardrails.FORBIDDEN_PATTERNS:
            if re.search(pattern, prompt, re.IGNORECASE):
                detected.append(f"Forbidden pattern: {pattern}")
        
        for pattern in Guardrails.INJECTION_PATTERNS:
            if re.search(pattern, prompt, re.IGNORECASE):
                detected.append(f"Injection pattern: {pattern}")
        
        for pattern in Guardrails.PATH_TRAVERSAL_PATTERNS:
            if re.search(pattern, prompt, re.IGNORECASE):
                detected.append(f"Path traversal: {pattern}")
        
        if detected:
            return {"is_safe": False, "reason": "; ".join(detected), "detected": detected}
        
        return {"is_safe": True, "reason": None, "detected": []}
    
    @staticmethod
    def check_length(prompt: str, max_length: int = 5000) -> bool:
        if len(prompt) > max_length:
            return False
        if len(prompt) == 0:
            return False
        return True
    
    @staticmethod
    def check_encoding(prompt: str) -> bool:
        try:
            prompt.encode('utf-8').decode('utf-8')
            return True
        except (UnicodeEncodeError, UnicodeDecodeError):
            return False
    
    @staticmethod
    def validate_full(prompt: str, max_length: int = 5000) -> Dict:
        if not Guardrails.check_length(prompt, max_length):
            return {"is_safe": False, "reason": f"Prompt exceeds max length {max_length}"}
        
        if not Guardrails.check_encoding(prompt):
            return {"is_safe": False, "reason": "Invalid encoding"}
        
        return Guardrails.validate_prompt(prompt)


__all__ = ["Guardrails"]