from pydantic import BaseModel
from typing import List, Optional
import re

class SecurityIssue(BaseModel):
    severity: str
    pattern: str
    line: Optional[int] = None
    message: str

class SecurityCheckResult(BaseModel):
    safe: bool
    issues: List[SecurityIssue]

class SecurityChecker:
    """Security pattern detection"""
    
    FORBIDDEN_PATTERNS = {
        'os_execute': r'os\s*\.\s*execute|os\s*\.\s*system',
        'io_open': r'io\s*\.\s*open|io\s*\.\s*write',
        'debug_module': r'debug\s*\.\s*',
    }
    
    @staticmethod
    def check(code: str) -> SecurityCheckResult:
        issues = []
        lines = code.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for pattern_name, pattern in SecurityChecker.FORBIDDEN_PATTERNS.items():
                if re.search(pattern, line, re.IGNORECASE):
                    issues.append(SecurityIssue(
                        severity="error",
                        pattern=pattern_name,
                        line=line_num,
                        message=f"Forbidden pattern: {pattern_name}"
                    ))
        
        safe = all(issue.severity != "error" for issue in issues)
        
        return SecurityCheckResult(safe=safe, issues=issues)